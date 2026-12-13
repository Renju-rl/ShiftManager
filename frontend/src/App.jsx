import { BrowserRouter, Routes, Route } from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Sidebar from "./components/Sidebar";
import Navbar from "./components/Navbar";

import AddEmployee from "./pages/AddEmployee";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Employees from "./pages/Employees";
import Shifts from "./pages/Shifts";
import Emergency from "./pages/Emergency";
import Leave from "./pages/Leave";
import Expenses from "./pages/Expenses";
import Notifications from "./pages/Notifications";
import Register from "./pages/Register";

import "./App.css";

function Layout({ children }) {
    return (
        <div className="app-layout">
            <Sidebar />

            <div className="main-section">
                <Navbar />
                {children}
            </div>
        </div>
    );
}

function App() {
    return (
        <AuthProvider>
            <BrowserRouter>
                <Routes>
                    <Route path="/login" element={<Login />} />

                    <Route path="/" element={
                        <ProtectedRoute>
                            <Layout><Dashboard /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/employees" element={
                        <ProtectedRoute>
                            <Layout><Employees /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/shifts" element={
                        <ProtectedRoute>
                            <Layout><Shifts /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/emergency" element={
                        <ProtectedRoute>
                            <Layout><Emergency /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/leave" element={
                        <ProtectedRoute>
                            <Layout><Leave /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/expenses" element={
                        <ProtectedRoute>
                            <Layout><Expenses /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/notifications" element={
                        <ProtectedRoute>
                            <Layout><Notifications /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/add-employee" element={
                        <ProtectedRoute>
                            <Layout><AddEmployee /></Layout>
                        </ProtectedRoute>
                    } />

                    <Route path="/register" element={<Register />} />
                </Routes>
            </BrowserRouter>
        </AuthProvider>
    );
}

export default App;