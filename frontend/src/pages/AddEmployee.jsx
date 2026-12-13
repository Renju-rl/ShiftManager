import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

function AddEmployee() {

    const navigate = useNavigate();

    const [form, setForm] = useState({
        employee_name: "",
        email: "",
        password: "",
        phone: "",
        department: "",
        designation: "",
        skills: "",
        is_available: true
    });

    const [message, setMessage] = useState("");
    const [error, setError] = useState("");

    const handleChange = (e) => {
        const { name, value, type, checked } = e.target;

        setForm({
            ...form,
            [name]: type === "checkbox" ? checked : value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        try {
            const response = await api.post("/employees/create", form);

            setMessage(response.data.message);

            setTimeout(() => {
                navigate("/employees");
            }, 1000);

        } catch (err) {
            setError(
                err.response?.data?.detail || "Unable to create employee"
            );
        }
    };

    return (
        <div className="page">

            <h2>Add New Employee</h2>

            {message && <p>{message}</p>}
            {error && <p className="error">{error}</p>}

            <form onSubmit={handleSubmit}>

                <input
                    name="employee_name"
                    placeholder="Employee Name"
                    value={form.employee_name}
                    onChange={handleChange}
                    required
                />

                <input
                    name="email"
                    type="email"
                    placeholder="Email"
                    value={form.email}
                    onChange={handleChange}
                    required
                />

                <input
                    name="password"
                    type="password"
                    placeholder="Password"
                    value={form.password}
                    onChange={handleChange}
                    required
                />

                <input
                    name="phone"
                    placeholder="Phone"
                    value={form.phone}
                    onChange={handleChange}
                    required
                />

                <input
                    name="department"
                    placeholder="Department"
                    value={form.department}
                    onChange={handleChange}
                    required
                />

                <input
                    name="designation"
                    placeholder="Designation"
                    value={form.designation}
                    onChange={handleChange}
                    required
                />

                <input
                    name="skills"
                    placeholder="Skills (Python, React, SQL)"
                    value={form.skills}
                    onChange={handleChange}
                    required
                />

                <label>
                    <input
                        type="checkbox"
                        name="is_available"
                        checked={form.is_available}
                        onChange={handleChange}
                    />
                    Available
                </label>

                <button type="submit">
                    Save Employee
                </button>

            </form>

        </div>
    );
}

export default AddEmployee;