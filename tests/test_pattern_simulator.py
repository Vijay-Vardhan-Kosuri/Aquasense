from data_engineering.sample_data.pattern_simulator import simulate_household_reading
from data_engineering.sample_data.excel_template_builder import build_sample_dataframe

def test_simulator_and_excel_builder():
    val = simulate_household_reading(4, inject_leak=True)
    assert val > 1200.0
    df = build_sample_dataframe(["MTR-1", "MTR-2"])
    assert len(df) == 2
