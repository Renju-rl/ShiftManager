import { NavLink } from "react-router-dom";
import {
    LayoutDashboard, Users, CalendarDays,
    Clock, CalendarCheck, Receipt, Bell, LogOut
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

function Sidebar() {
    const { user, logout } = useAuth();

    const links = [
        { name: "Dashboard", path: "/", icon: LayoutDashboard },
        { name: "Shifts", path: "/shifts", icon: CalendarDays },
        { name: "Emergency", path: "/emergency", icon: Clock },
        { name: "Leave", path: "/leave", icon: CalendarCheck },
        { name: "Expenses", path: "/expenses", icon: Receipt },
        { name: "Notifications", path: "/notifications", icon: Bell }
    ];

    return (
        <aside className="sidebar">
            <h2>ShiftManager</h2>

            <p className="sidebar-user">
                {user?.username || user?.employee_name}
            </p>

            <nav>
                {user?.role === "manager" && (
                    <NavLink to="/employees" className="nav-link">
                        <Users size={19} />
                        Employees
                    </NavLink>
                )}

                {links.map((link) => {
                    const Icon = link.icon;

                    return (
                        <NavLink
                            key={link.path}
                            to={link.path}
                            className="nav-link"
                        >
                            <Icon size={19} />
                            {link.name}
                        </NavLink>
                    );
                })}
            </nav>

            <button className="logout-button" onClick={logout}>
                <LogOut size={18} /> Logout
            </button>
        </aside>
    );
}

export default Sidebar;
