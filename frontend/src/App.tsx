import { Suspense, lazy, useEffect } from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import { Loading, ToastProvider } from "./components/ui";
import { api } from "./lib/api";
import { AuthProvider } from "./lib/auth";
import { setRefreshSeconds } from "./lib/hooks";
const Analytics = lazy(() => import("./pages/Analytics"));
const MapPage = lazy(() => import("./pages/MapPage"));
const Monitoring = lazy(() => import("./pages/Monitoring"));
const Multilingual = lazy(() => import("./pages/Multilingual"));
const Needs = lazy(() => import("./pages/Needs"));
const Overview = lazy(() => import("./pages/Overview"));
const Rescue = lazy(() => import("./pages/Rescue"));
const Resources = lazy(() => import("./pages/Resources"));
const SettingsPage = lazy(() => import("./pages/SettingsPage"));
const Verification = lazy(() => import("./pages/Verification"));

function NotFound() {
  return <div className="py-24 text-center"><h1 className="text-2xl font-semibold">Page not found</h1><p className="mt-2 text-sm text-muted">Use the menu to go back to a dashboard page.</p></div>;
}

export default function App() {
  useEffect(() => { api<{ refresh_seconds: number }>("/api/settings").then((s) => setRefreshSeconds(s.refresh_seconds)).catch(() => {}); }, []);
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
          <Suspense fallback={<Loading />}>
          <Routes>
            <Route element={<Layout />}>
              <Route index element={<Overview />} />
              <Route path="monitoring" element={<Monitoring />} />
              <Route path="map" element={<MapPage />} />
              <Route path="rescue" element={<Rescue />} />
              <Route path="resources" element={<Resources />} />
              <Route path="needs" element={<Needs />} />
              <Route path="verification" element={<Verification />} />
              <Route path="analytics" element={<Analytics />} />
              <Route path="multilingual" element={<Multilingual />} />
              <Route path="settings" element={<SettingsPage />} />
              <Route path="*" element={<NotFound />} />
            </Route>
          </Routes>
          </Suspense>
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}
