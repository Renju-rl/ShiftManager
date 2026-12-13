import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

function Employees() {
    const [employees, setEmployees] = useState([]);
    const [error, setError] = useState("");
    const [editEmployee, setEditEmployee] = useState(null);

    const loadEmployees = async () => {
        try {
            setError("");
            const response = await api.get("/employees/");
            setEmployees(response.data);
        } catch (err) {
            setError(err.response?.data?.detail || "Unable to load employees");
        }
    };

    useEffect(() => {
        loadEmployees();
    }, []);

    const handleEdit = (employee) => {
        setEditEmployee({
            ...employee,
            is_available: Boolean(employee.is_available)
        });
    };

    const handleUpdate = async (e) => {
        e.preventDefault();

        try {
            await api.put(`/employees/${editEmployee.id}`, editEmployee);
            alert("Employee updated successfully!");
            setEditEmployee(null);
            loadEmployees();
        } catch (err) {
            alert(err.response?.data?.detail || "Unable to update employee");
        }
    };

    const handleDelete = async (employeeId) => {
        if (!window.confirm("Are you sure you want to delete this employee?")) {
            return;
        }

        try {
            await api.delete(`/employees/${employeeId}`);
            alert("Employee deleted successfully!");
            loadEmployees();
        } catch (err) {
            alert(err.response?.data?.detail || "Unable to delete employee");
        }
    };

    return (
        <div className="page">

            <div className="page-header">
                <h2>Employee Management</h2>

                <Link to="/add-employee">
                    <button>Add New Employee</button>
                </Link>
            </div>

            {error && <p className="error">{error}</p>}

            <div className="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Phone</th>
                            <th>Department</th>
                            <th>Designation</th>
                            <th>Skills</th>
                            <th>Availability</th>
                            <th>Actions</th>
                        </tr>
                    </thead>

                    <tbody>
                        {employees.map((employee) => (
                            <tr key={employee.id}>
                                <td>{employee.id}</td>
                                <td>{employee.employee_name}</td>
                                <td>{employee.phone || "N/A"}</td>
                                <td>{employee.department || "N/A"}</td>
                                <td>{employee.designation || "N/A"}</td>
                                <td>{employee.skills || "N/A"}</td>
                                <td>
                                    {employee.is_available ? "Available" : "Unavailable"}
                                </td>
                                <td>
                                    <button onClick={() => handleEdit(employee)}>
                                        Edit
                                    </button>

                                    <button
                                        onClick={() => handleDelete(employee.id)}
                                        style={{ marginLeft: "8px" }}
                                    >
                                        Delete
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {editEmployee && (
                <div className="edit-form">
                    <h3>Edit Employee</h3>

                    <form onSubmit={handleUpdate}>
                        <input
                            type="text"
                            placeholder="Employee Name"
                            value={editEmployee.employee_name || ""}
                            onChange={(e) =>
                                setEditEmployee({
                                    ...editEmployee,
                                    employee_name: e.target.value
                                })
                            }
                            required
                        />

                        <input
                            type="text"
                            placeholder="Phone"
                            value={editEmployee.phone || ""}
                            onChange={(e) =>
                                setEditEmployee({
                                    ...editEmployee,
                                    phone: e.target.value
                                })
                            }
                        />

                        <input
                            type="text"
                            placeholder="Department"
                            value={editEmployee.department || ""}
                            onChange={(e) =>
                                setEditEmployee({
                                    ...editEmployee,
                                    department: e.target.value
                                })
                            }
                        />

                        <input
                            type="text"
                            placeholder="Designation"
                            value={editEmployee.designation || ""}
                            onChange={(e) =>
                                setEditEmployee({
                                    ...editEmployee,
                                    designation: e.target.value
                                })
                            }
                        />

                        <input
                            type="text"
                            placeholder="Skills"
                            value={editEmployee.skills || ""}
                            onChange={(e) =>
                                setEditEmployee({
                                    ...editEmployee,
                                    skills: e.target.value
                                })
                            }
                        />

                        <label>
                            <input
                                type="checkbox"
                                checked={editEmployee.is_available}
                                onChange={(e) =>
                                    setEditEmployee({
                                        ...editEmployee,
                                        is_available: e.target.checked
                                    })
                                }
                            />
                            Available
                        </label>

                        <br /><br />

                        <button type="submit">Save Changes</button>

                        <button
                            type="button"
                            onClick={() => setEditEmployee(null)}
                            style={{ marginLeft: "8px" }}
                        >
                            Cancel
                        </button>
                    </form>
                </div>
            )}
        </div>
    );
}

export default Employees;