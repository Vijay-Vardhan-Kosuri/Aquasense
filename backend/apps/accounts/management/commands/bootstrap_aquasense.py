import os
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Permission, Role, RoleCode, RolePermission, User, UserRole
from apps.accounts.permissions import PERMISSIONS_CATALOG, ROLE_DEFINITIONS, ROLE_PERMISSION_MAP
from apps.geography.models import City, DistributionZone, District, Locality, Organization
from apps.infrastructure.models import (
    Household,
    MaintenanceRecord,
    Pipeline,
    PipelineInspection,
    PumpingStation,
    Reservoir,
    StorageTank,
    WaterMeter,
    WaterSupplyRecord,
    WorkOrder,
)
from apps.operations.audit import record_audit_log
from apps.operations.models import Alert, Complaint
from apps.readings.models import ConsumptionRecord, DataSource, MeterReading
from data_engineering.etl.medallion_pipeline import run_medallion_etl
from data_science.anomaly_detection.isolation_forest_detector import run_isolation_forest_scan
from data_science.forecasting.demand_forecaster import generate_demand_forecasts


class Command(BaseCommand):
    help = "Initialize AquaSense RBAC roles, permissions, env-based Super Admin, and optional realistic demo dataset."

    def add_arguments(self, parser):
        parser.add_argument("--with-demo-data", action="store_true", help="Seed realistic municipal water network demo data.")

    def handle(self, *args, **options):
        with transaction.atomic():
            role_objs = {}
            for code, name, level, desc in ROLE_DEFINITIONS:
                role, _ = Role.objects.update_or_create(
                    code=code,
                    defaults={"name": name, "hierarchy_level": level, "description": desc},
                )
                role_objs[code] = role

            perm_objs = {}
            for p_code, mod, p_name in PERMISSIONS_CATALOG:
                perm, _ = Permission.objects.update_or_create(
                    code=p_code,
                    defaults={"module": mod, "name": p_name},
                )
                perm_objs[p_code] = perm

            for role_code, perm_codes in ROLE_PERMISSION_MAP.items():
                role = role_objs[role_code]
                for p_code in perm_codes:
                    RolePermission.objects.get_or_create(role=role, permission=perm_objs[p_code])

            admin_email = os.environ.get("AQUASENSE_ADMIN_EMAIL", "superadmin@aquasense.org").strip().lower()
            admin_password = os.environ.get("AQUASENSE_ADMIN_PASSWORD", "AquaAdmin@2026!")
            admin_name = os.environ.get("AQUASENSE_ADMIN_NAME", "AquaSense Super Administrator")

            admin_user, created = User.objects.get_or_create(
                email=admin_email,
                defaults={
                    "full_name": admin_name,
                    "role_code": RoleCode.SUPER_ADMIN,
                    "is_staff": True,
                    "is_superuser": True,
                    "is_active": True,
                },
            )
            if created:
                admin_user.set_password(admin_password)
                admin_user.save()
            UserRole.objects.get_or_create(user=admin_user, role=role_objs[RoleCode.SUPER_ADMIN])

        self.stdout.write(self.style.SUCCESS(f"RBAC roles & Super Admin verified ({admin_email})."))

        if options.get("with_demo_data"):
            self._seed_demo_data(role_objs, admin_user)

    def _seed_demo_data(self, role_objs, admin_user):
        random.seed(42)
        demo_pw = os.environ.get("AQUASENSE_DEMO_PASSWORD", "AquaDemo@2026!")

        org1, _ = Organization.objects.get_or_create(
            code="MJB",
            defaults={
                "name": "Metro Jal Municipal Water Authority",
                "org_type": Organization.OrgType.MUNICIPAL_AUTHORITY,
                "contact_email": "operations@metrojal.org",
                "contact_phone": "+91-40-2345-8800",
                "headquarters_address": "14 Watershed Plaza, Central District",
            },
        )
        org2, _ = Organization.objects.get_or_create(
            code="GVCWT",
            defaults={
                "name": "GreenValley Community Water Trust",
                "org_type": Organization.OrgType.COMMUNITY_BOARD,
                "contact_email": "care@greenvalleywater.org",
                "contact_phone": "+91-40-2399-4120",
                "headquarters_address": "88 Meadow Commons, East Basin",
            },
        )

        dist1, _ = District.objects.get_or_create(organization=org1, code="DIST-HYD-C", defaults={"name": "Central Watershed District", "state_region": "Telangana"})
        city1, _ = City.objects.get_or_create(district=dist1, code="HYD", defaults={"name": "Hyderabad Metro", "latitude": 17.3850, "longitude": 78.4867, "population": 1250000})

        zone1, _ = DistributionZone.objects.get_or_create(
            code="ZONE-CEN",
            defaults={"organization": org1, "city": city1, "name": "Central Heritage Zone", "target_pressure_bar": 3.4, "daily_supply_target_liters": 420000, "latitude": 17.4065, "longitude": 78.4772, "status": DistributionZone.ZoneStatus.NORMAL},
        )
        zone2, _ = DistributionZone.objects.get_or_create(
            code="ZONE-NRD",
            defaults={"organization": org1, "city": city1, "name": "North Ridge Zone", "target_pressure_bar": 3.1, "daily_supply_target_liters": 360000, "latitude": 17.4486, "longitude": 78.3908, "status": DistributionZone.ZoneStatus.ALERT},
        )
        zone3, _ = DistributionZone.objects.get_or_create(
            code="ZONE-LKV",
            defaults={"organization": org2, "city": city1, "name": "Lakeview Community Zone", "target_pressure_bar": 3.0, "daily_supply_target_liters": 240000, "latitude": 17.4239, "longitude": 78.4421, "status": DistributionZone.ZoneStatus.NORMAL},
        )

        localities_cfg = [
            (zone1, "LOC-BJH", "Banjara Green Enclave", 17.4156, 78.4347, "24x7 Continuous", Locality.SupplySchedule.CONTINUOUS, "adequate"),
            (zone1, "LOC-JBH", "Jubilee Terraces", 17.4319, 78.4071, "06:00–09:00 & 17:00–20:00", Locality.SupplySchedule.MORNING_EVENING, "adequate"),
            (zone2, "LOC-KPH", "Kukatpally Ridge", 17.4849, 78.4138, "05:30–08:30 Morning Window", Locality.SupplySchedule.MORNING_ONLY, "low_pressure"),
            (zone2, "LOC-MDH", "Madhapur Tech Commons", 17.4483, 78.3915, "06:00–10:00 & 18:00–21:00", Locality.SupplySchedule.MORNING_EVENING, "high_demand"),
            (zone3, "LOC-HSR", "Hussain Sagar East", 17.4239, 78.4738, "06:00–09:00 & 17:00–20:00", Locality.SupplySchedule.MORNING_EVENING, "adequate"),
        ]
        localities = []
        for z, code, name, lat, lng, win, sched, avail in localities_cfg:
            loc, _ = Locality.objects.get_or_create(
                code=code,
                defaults={"zone": z, "name": name, "latitude": lat, "longitude": lng, "supply_window_description": win, "supply_schedule": sched, "availability_status": avail},
            )
            localities.append(loc)

        # Provision 1 demo account per remaining role
        demo_users_cfg = [
            ("authority@aquasense.org", "Priya Nair", RoleCode.WATER_AUTHORITY_ADMIN, org1, None),
            ("zonemanager@aquasense.org", "Arjun Deshmukh", RoleCode.ZONE_MANAGER, org1, zone2),
            ("engineer@aquasense.org", "Vikram Menon", RoleCode.FIELD_ENGINEER, org1, zone2),
            ("technician@aquasense.org", "Kiran Rao", RoleCode.FIELD_TECHNICIAN, org1, zone2),
            ("analyst@aquasense.org", "Meera Kulkarni", RoleCode.DATA_ANALYST, org1, None),
            ("resident@aquasense.org", "Ananya Sharma", RoleCode.RESIDENT, org1, zone1),
            ("auditor@aquasense.org", "Ramesh Iyer", RoleCode.AUDITOR, org1, None),
        ]
        role_users = {}
        for email, full_name, r_code, org, zone in demo_users_cfg:
            u, u_created = User.objects.get_or_create(
                email=email,
                defaults={"full_name": full_name, "role_code": r_code, "organization": org, "assigned_zone": zone, "is_active": True},
            )
            if u_created:
                u.set_password(demo_pw)
                u.save()
            UserRole.objects.get_or_create(user=u, role=role_objs[r_code])
            role_users[r_code] = u

        # Reservoirs, Storage Tanks, Pumping Stations, Pipelines
        res1, _ = Reservoir.objects.get_or_create(
            code="RES-OSMAN-01",
            defaults={"organization": org1, "zone": zone1, "name": "Osman Sagar Main Reservoir", "capacity_liters": 45000000, "current_level_liters": 34200000, "latitude": 17.3765, "longitude": 78.3012, "status": Reservoir.Status.OPERATIONAL},
        )
        res2, _ = Reservoir.objects.get_or_create(
            code="RES-HIMAYAT-02",
            defaults={"organization": org1, "zone": zone2, "name": "Himayat Ridge Balancing Reservoir", "capacity_liters": 28000000, "current_level_liters": 9200000, "latitude": 17.4620, "longitude": 78.3680, "status": Reservoir.Status.LOW_LEVEL},
        )

        StorageTank.objects.get_or_create(
            code="TNK-BJH-OHT",
            defaults={"organization": org1, "locality": localities[0], "name": "Banjara Hills Overhead Tank", "tank_type": StorageTank.TankType.OVERHEAD, "capacity_liters": 850000, "current_level_liters": 710000, "latitude": 17.4170, "longitude": 78.4360, "status": "operational"},
        )
        StorageTank.objects.get_or_create(
            code="TNK-KPH-UGT",
            defaults={"organization": org1, "locality": localities[2], "name": "Kukatpally Underground Sump", "tank_type": StorageTank.TankType.UNDERGROUND, "capacity_liters": 1200000, "current_level_liters": 540000, "latitude": 17.4860, "longitude": 78.4150, "status": "low_level"},
        )

        PumpingStation.objects.get_or_create(
            code="PMP-CEN-01",
            defaults={"organization": org1, "zone": zone1, "name": "Central Booster Pump House", "max_flow_lpm": 4500, "active_flow_lpm": 3620, "discharge_pressure_bar": 3.55, "latitude": 17.4110, "longitude": 78.4550, "status": "running"},
        )
        PumpingStation.objects.get_or_create(
            code="PMP-NRD-02",
            defaults={"organization": org1, "zone": zone2, "name": "North Ridge High-Lift Station", "max_flow_lpm": 3800, "active_flow_lpm": 3480, "discharge_pressure_bar": 2.65, "latitude": 17.4540, "longitude": 78.3990, "status": "pressure_warning"},
        )

        pipe1, _ = Pipeline.objects.get_or_create(
            code="PIPE-CEN-101",
            defaults={"organization": org1, "zone": zone1, "locality": localities[0], "name": "Banjara Trunk Main 300mm", "material": "Ductile Iron", "diameter_mm": 300, "length_km": 4.2, "upstream_flow_lpm": 1820, "downstream_flow_lpm": 1765, "start_lat": 17.4065, "start_lng": 78.4550, "end_lat": 17.4170, "end_lng": 78.4347, "status": Pipeline.Status.ACTIVE},
        )
        pipe2, _ = Pipeline.objects.get_or_create(
            code="PIPE-NRD-204",
            defaults={"organization": org1, "zone": zone2, "locality": localities[2], "name": "Kukatpally Ridge Feeder Line", "material": "HDPE PN16", "diameter_mm": 250, "length_km": 3.8, "upstream_flow_lpm": 1650, "downstream_flow_lpm": 1180, "start_lat": 17.4540, "start_lng": 78.3990, "end_lat": 17.4849, "end_lng": 78.4138, "status": Pipeline.Status.SUSPECTED_LEAK},
        )
        pipe3, _ = Pipeline.objects.get_or_create(
            code="PIPE-MDH-309",
            defaults={"organization": org1, "zone": zone2, "locality": localities[3], "name": "Madhapur Distribution Loop", "material": "Ductile Iron", "diameter_mm": 200, "length_km": 2.9, "upstream_flow_lpm": 1410, "downstream_flow_lpm": 1350, "start_lat": 17.4483, "start_lng": 78.3915, "end_lat": 17.4319, "end_lng": 78.4071, "status": Pipeline.Status.ACTIVE},
        )

        pipelines_by_loc = {localities[0].id: pipe1, localities[1].id: pipe1, localities[2].id: pipe2, localities[3].id: pipe3, localities[4].id: pipe1}

        # Households & WaterMeters
        meters = []
        for idx in range(1, 21):
            loc = localities[(idx - 1) % len(localities)]
            acct = f"HH-2026-{idx:03d}"
            conn_type = Household.ConnectionType.COMMERCIAL if idx % 6 == 0 else Household.ConnectionType.RESIDENTIAL
            is_vacant = idx == 13
            resident = role_users[RoleCode.RESIDENT] if idx == 1 else None
            hh, _ = Household.objects.get_or_create(
                account_number=acct,
                defaults={
                    "organization": loc.zone.organization,
                    "locality": loc,
                    "resident_user": resident,
                    "connection_type": conn_type,
                    "occupants_count": 12 if conn_type == Household.ConnectionType.COMMERCIAL else random.randint(2, 6),
                    "address_line": f"Plot {10 + idx}, {loc.name}",
                    "latitude": float(loc.latitude) + random.uniform(-0.008, 0.008),
                    "longitude": float(loc.longitude) + random.uniform(-0.008, 0.008),
                    "is_vacant": is_vacant,
                    "monthly_tariff_per_kl": 28.00 if conn_type == Household.ConnectionType.COMMERCIAL else 18.50,
                },
            )
            meter, _ = WaterMeter.objects.get_or_create(
                meter_serial=f"MTR-AQS-{idx:04d}",
                defaults={
                    "household": hh,
                    "pipeline": pipelines_by_loc[loc.id],
                    "is_simulated_iot": True,
                    "last_reading_value": 10000.0 + idx * 350.0,
                    "status": WaterMeter.MeterStatus.FAULTY if idx == 17 else WaterMeter.MeterStatus.ACTIVE,
                    "installed_at": timezone.now().date() - timedelta(days=365),
                },
            )
            meters.append(meter)

        # 21 Days of Readings & Supply Records if none exist
        if MeterReading.objects.count() < 50:
            today = timezone.now().date()
            for day_offset in range(21, 0, -1):
                day_date = today - timedelta(days=day_offset)
                ts = timezone.make_aware(timezone.datetime.combine(day_date, timezone.datetime.min.time())) + timedelta(hours=8)

                for idx, meter in enumerate(meters, start=1):
                    hh = meter.household
                    expected = hh.occupants_count * 145.0
                    if hh.is_vacant:
                        consumption = 390.0 if day_offset <= 2 else 0.0
                    elif idx in (3, 8) and day_offset <= 2:
                        consumption = round(expected * 3.1, 2)  # Sudden spike for IsolationForest
                    else:
                        consumption = round(expected * random.uniform(0.85, 1.18), 2)

                    prev_val = round(meter.last_reading_value, 2)
                    curr_val = round(prev_val + consumption, 2)
                    idem_key = f"SEED-{meter.meter_serial}-{day_date.isoformat()}"
                    if not MeterReading.objects.filter(idempotency_key=idem_key).exists():
                        MeterReading.objects.create(
                            meter=meter,
                            household=hh,
                            zone=hh.locality.zone,
                            reading_timestamp=ts,
                            previous_reading=prev_val,
                            current_reading=curr_val,
                            consumption_liters=consumption,
                            meter_status=meter.status,
                            data_source="simulated_iot",
                            idempotency_key=idem_key,
                        )
                        meter.last_reading_value = curr_val
                        meter.last_reading_at = ts
                        meter.save(update_fields=["last_reading_value", "last_reading_at"])

                        ConsumptionRecord.objects.update_or_create(
                            household=hh,
                            period_date=day_date,
                            defaults={
                                "locality": hh.locality,
                                "zone": hh.locality.zone,
                                "total_liters": consumption,
                                "peak_hour_liters": round(consumption * 0.28, 2),
                                "baseline_expected_liters": expected,
                                "wastage_indicator_liters": max(0.0, round(consumption - expected, 2)),
                                "estimated_bill_amount": round((consumption / 1000.0) * float(hh.monthly_tariff_per_kl), 2),
                            },
                        )

                # Zone Supply Records
                for z, res in [(zone1, res1), (zone2, res2)]:
                    billed = sum(
                        ConsumptionRecord.objects.filter(zone=z, period_date=day_date).values_list("total_liters", flat=True)
                    )
                    loss_factor = 1.24 if z == zone2 else 1.08
                    supplied = round(max(billed, 2500.0) * loss_factor, 2)
                    loss = round(supplied - billed, 2)
                    eff = round((billed / max(supplied, 1.0)) * 100.0, 2)
                    WaterSupplyRecord.objects.get_or_create(
                        zone=z,
                        locality=None,
                        supply_date=day_date,
                        defaults={
                            "organization": z.organization,
                            "reservoir": res,
                            "volume_supplied_liters": supplied,
                            "volume_billed_consumed_liters": round(billed, 2),
                            "distribution_loss_liters": loss,
                            "efficiency_pct": eff,
                            "pressure_avg_bar": float(z.target_pressure_bar) - (0.4 if z == zone2 else 0.05),
                        },
                    )

        DataSource.objects.get_or_create(
            organization=org1,
            source_type=DataSource.SourceType.SIMULATED_IOT,
            defaults={"name": "AquaSense Simulated AMI Stream (Demo)", "endpoint_or_topic": "sim://aquasense/meters", "is_simulated": True},
        )

        # Run Bronze -> Silver -> Gold ETL, Isolation Forest, and Forecasting
        run_medallion_etl(organization=org1, run_mode="bootstrap_batch")
        run_medallion_etl(organization=org2, run_mode="bootstrap_batch")
        run_isolation_forest_scan()
        generate_demand_forecasts()

        # Sample WorkOrder, Inspection, Maintenance, Alert, Complaint
        wo, _ = WorkOrder.objects.get_or_create(
            order_code="WO-2026-101",
            defaults={
                "organization": org1,
                "zone": zone2,
                "pipeline": pipe2,
                "assigned_to": role_users[RoleCode.FIELD_TECHNICIAN],
                "created_by": role_users[RoleCode.ZONE_MANAGER],
                "title": "Acoustic leak sweep on Kukatpally Ridge Feeder Line",
                "description": "Inspect joint valves along km 1.2–2.4 where upstream/downstream flow dropped 28%.",
                "priority": "high",
                "status": WorkOrder.Status.IN_PROGRESS,
                "scheduled_date": timezone.now().date(),
            },
        )
        PipelineInspection.objects.get_or_create(
            pipeline=pipe2,
            inspector=role_users[RoleCode.FIELD_ENGINEER],
            defaults={
                "inspection_date": timezone.now() - timedelta(hours=5),
                "pressure_reading_bar": 2.1,
                "physical_leak_confirmed": False,
                "findings": "Pressure drop confirmed at valve chamber V-14; acoustic crew scheduled.",
            },
        )
        MaintenanceRecord.objects.get_or_create(
            work_order=wo,
            defaults={
                "pipeline": pipe1,
                "performed_by": role_users[RoleCode.FIELD_TECHNICIAN],
                "activity_type": "Valve Gasket Replacement",
                "summary": "Replaced worn flange gasket on Banjara Trunk Main air-release valve.",
                "cost_estimate": 420.00,
                "water_loss_prevented_liters_day": 1450.0,
                "performed_at": timezone.now() - timedelta(days=2),
            },
        )
        Alert.objects.get_or_create(
            alert_code="ALT-RES-LOW-01",
            defaults={
                "organization": org1,
                "zone": zone2,
                "assigned_authority": role_users[RoleCode.ZONE_MANAGER],
                "severity": Alert.Severity.HIGH,
                "category": Alert.Category.LOW_RESERVOIR,
                "location_label": "Himayat Ridge Balancing Reservoir",
                "description": "Reservoir storage dropped to 32.8% of rated capacity.",
            },
        )
        Complaint.objects.get_or_create(
            ticket_number="CMP-2026-001",
            defaults={
                "organization": org1,
                "zone": zone1,
                "locality": localities[0],
                "household": meters[0].household,
                "meter": meters[0],
                "submitted_by": role_users[RoleCode.RESIDENT],
                "assigned_to": role_users[RoleCode.FIELD_ENGINEER],
                "category": Complaint.Category.LOW_PRESSURE,
                "subject": "Evening pressure drop near Block C",
                "description": "Water pressure drops noticeably after 18:30 on upper floors.",
                "status": Complaint.Status.INVESTIGATING,
            },
        )
        record_audit_log(admin_user, "SYSTEM_BOOTSTRAP", "Organization", org1.id, {"demo_data": True})
        self.stdout.write(self.style.SUCCESS("Demo water network, ETL layers, IsolationForest & Forecasts seeded!"))
