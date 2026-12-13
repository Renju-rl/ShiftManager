import { Bell } from "lucide-react";
import { useAuth } from "../context/AuthContext";

function Navbar() {
    const { user } = useAuth();

    return (
        <header className="navbar">
            <h3>Workforce Management</h3>

            <div className="navbar-user">
                <Bell size={20} />
                <span>{user?.username || "User"}</span>
            </div>
        </header>
    );
}

export default Navbar;