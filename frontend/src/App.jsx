import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { ToastProvider } from "./context/ToastContext";
import LandingPage from "./pages/LandingPage";
import { LoginPage, RegisterPage } from "./pages/AuthPages";
import DashboardLayout from "./components/DashboardLayout";
import DashboardHome from "./pages/DashboardHome";
import InfrastructurePage from "./pages/InfrastructurePage";
import ReadingsIngestionPage from "./pages/ReadingsIngestionPage";
import AnalyticsAndForecastingPage from "./pages/AnalyticsAndForecastingPage";
import LeakageAndAlertsPage from "./pages/LeakageAndAlertsPage";
import DataEngineeringPage from "./pages/DataEngineeringPage";
import ComplaintsAndWorkOrdersPage from "./pages/ComplaintsAndWorkOrdersPage";
import GovernanceAndReportsPage from "./pages/GovernanceAndReportsPage";

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="min-h-screen bg-cream flex items-center justify-center text-forest-900 text-sm">Loading AquaSense...</div>;
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return children;
}

export default function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<DashboardHome />} />
              <Route path="infrastructure" element={<InfrastructurePage />} />
              <Route path="readings" element={<ReadingsIngestionPage />} />
              <Route path="analytics" element={<AnalyticsAndForecastingPage />} />
              <Route path="leakage" element={<LeakageAndAlertsPage />} />
              <Route path="pipelines" element={<DataEngineeringPage />} />
              <Route path="operations" element={<ComplaintsAndWorkOrdersPage />} />
              <Route path="reports" element={<GovernanceAndReportsPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}
