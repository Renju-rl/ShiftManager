// import { useEffect, useState } from "react";
// import api from "../services/api";
// import { useAuth } from "../context/AuthContext";

// function Shifts() {

//     const [shifts, setShifts] = useState([]);
//     const [error, setError] = useState("");

//     const { user } = useAuth();

//     const isManager = user?.role === "manager";

//     const loadShifts = async () => {
//         try {
//             const url = isManager ? "/shifts/" : "/shifts/my";

//             const response = await api.get(url);

//             setShifts(response.data);
//             setError("");

//         } catch (err) {
//             setError(err.response?.data?.detail || "Unable to load shifts");
//             console.log(err);
//         }
//     };

//     useEffect(() => {
//         if (user) {
//             loadShifts();
//         }
//     }, [user?.role]);

//     return (
//         <div className="page">

//             <h2>{isManager ? "Shift Management" : "My Shifts"}</h2>

//             {error && <p className="error">{error}</p>}

//             <table>
//                 <thead>
//                     <tr>
//                         {isManager && <th>Employee ID</th>}
//                         <th>Date</th>
//                         <th>Start Time</th>
//                         <th>End Time</th>
//                         <th>Required Skill</th>
//                         <th>Status</th>
//                     </tr>
//                 </thead>

//                 <tbody>

//                     {shifts.map((shift) => (

//                         <tr key={shift.id}>

//                             {isManager && (
//                                 <td>{shift.employee_id}</td>
//                             )}

//                             <td>{shift.shift_date}</td>
//                             <td>{shift.start_time}</td>
//                             <td>{shift.end_time}</td>
//                             <td>{shift.required_skill}</td>
//                             <td>{shift.status}</td>

//                         </tr>

//                     ))}

//                     {shifts.length === 0 && (
//                         <tr>
//                             <td colSpan={isManager ? 6 : 5}>
//                                 No shifts found.
//                             </td>
//                         </tr>
//                     )}

//                 </tbody>
//             </table>

//         </div>
//     );
// }

// export default Shifts;




import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

function Shifts() {
    const { user } = useAuth();

    const isManager = user?.role === "manager";

    const [shifts, setShifts] = useState([]);
    const [employees, setEmployees] = useState([]);
    const [showForm, setShowForm] = useState(false);
    const [editingId, setEditingId] = useState(null);
    const [error, setError] = useState("");

    const emptyForm = {
        employee_id: "",
        shift_date: "",
        start_time: "",
        end_time: "",
        required_skill: ""
    };

    const [form, setForm] = useState(emptyForm);

    // Load shifts
    const loadShifts = async () => {
        try {
            const url = isManager ? "/shifts/" : "/shifts/my";

            const response = await api.get(url);
            setShifts(response.data);
            setError("");
        } catch (err) {
            setError(err.response?.data?.detail || "Unable to load shifts");
        }
    };

    // Load employees for manager
    const loadEmployees = async () => {
        if (!isManager) return;

        try {
            const response = await api.get("/employees/");
            setEmployees(response.data);
        } catch (err) {
            setError(err.response?.data?.detail || "Unable to load employees");
        }
    };

    useEffect(() => {
        if (user) {
            loadShifts();
            loadEmployees();
        }
    }, [user?.role]);

    // Handle form inputs
    const handleChange = (e) => {
        setForm({
            ...form,
            [e.target.name]: e.target.value
        });
    };

    // Open new shift form
    const openAddForm = () => {
        setEditingId(null);
        setForm(emptyForm);
        setShowForm(true);
    };

    // Edit shift
    const handleEdit = (shift) => {
        setEditingId(shift.id);

        setForm({
            employee_id: shift.employee_id,
            shift_date: shift.shift_date,
            start_time: shift.start_time,
            end_time: shift.end_time,
            required_skill: shift.required_skill || ""
        });

        setShowForm(true);
    };

    // Save shift
    const handleSubmit = async (e) => {
        e.preventDefault();

        try {
            const data = {
                ...form,
                employee_id: Number(form.employee_id)
            };

            if (editingId) {
                await api.put(`/shifts/${editingId}`, data);
                alert("Shift updated successfully!");
            } else {
                await api.post("/shifts/", data);
                alert("Shift assigned successfully!");
            }

            setShowForm(false);
            setForm(emptyForm);
            setEditingId(null);

            loadShifts();

        } catch (err) {
            alert(err.response?.data?.detail || "Unable to save shift");
        }
    };

    // Delete shift
    const handleDelete = async (id) => {
        const confirmDelete = window.confirm(
            "Are you sure you want to delete this shift?"
        );

        if (!confirmDelete) return;

        try {
            await api.delete(`/shifts/${id}`);
            alert("Shift deleted successfully!");
            loadShifts();
        } catch (err) {
            alert(err.response?.data?.detail || "Unable to delete shift");
        }
    };

    // Find employee name
    const getEmployeeName = (employeeId) => {
        const employee = employees.find(
            (emp) => emp.id === employeeId
        );

        return employee ? employee.employee_name : `Employee ${employeeId}`;
    };

    return (
        <div className="page">

            <div className="page-header">
                <h2>{isManager ? "Shift Management" : "My Shifts"}</h2>

                {isManager && (
                    <button onClick={openAddForm}>
                        + Assign New Shift
                    </button>
                )}
            </div>

            {error && <p className="error">{error}</p>}

            {/* Assign / Edit Shift Form */}

            {showForm && isManager && (
                <div className="edit-form">

                    <h3>
                        {editingId ? "Edit Shift" : "Assign New Shift"}
                    </h3>

                    <form onSubmit={handleSubmit}>

                        <label>Employee</label>

                        <select
                            name="employee_id"
                            value={form.employee_id}
                            onChange={handleChange}
                            required
                        >
                            <option value="">Select Employee</option>

                            {employees.map((employee) => (
                                <option
                                    key={employee.id}
                                    value={employee.id}
                                    disabled={!employee.is_available}
                                >
                                    {employee.employee_name}
                                    {!employee.is_available ? " (Unavailable)" : ""}
                                </option>
                            ))}
                        </select>

                        <label>Shift Date</label>

                        <input
                            type="date"
                            name="shift_date"
                            value={form.shift_date}
                            onChange={handleChange}
                            required
                        />

                        <label>Start Time</label>

                        <input
                            type="time"
                            name="start_time"
                            value={form.start_time}
                            onChange={handleChange}
                            required
                        />

                        <label>End Time</label>

                        <input
                            type="time"
                            name="end_time"
                            value={form.end_time}
                            onChange={handleChange}
                            required
                        />

                        <label>Required Skill</label>

                        <input
                            type="text"
                            name="required_skill"
                            placeholder="Example: Security"
                            value={form.required_skill}
                            onChange={handleChange}
                        />

                        <br /><br />

                        <button type="submit">
                            {editingId ? "Update Shift" : "Assign Shift"}
                        </button>

                        <button
                            type="button"
                            onClick={() => setShowForm(false)}
                        >
                            Cancel
                        </button>

                    </form>
                </div>
            )}

            {/* Shift Table */}

            <table>
                <thead>
                    <tr>
                        {isManager && <th>Employee</th>}
                        <th>Date</th>
                        <th>Start Time</th>
                        <th>End Time</th>
                        <th>Required Skill</th>
                        <th>Status</th>
                        {isManager && <th>Actions</th>}
                    </tr>
                </thead>

                <tbody>
                    {shifts.map((shift) => (
                        <tr key={shift.id}>

                            {isManager && (
                                <td>{getEmployeeName(shift.employee_id)}</td>
                            )}

                            <td>{shift.shift_date}</td>
                            <td>{shift.start_time}</td>
                            <td>{shift.end_time}</td>
                            <td>{shift.required_skill || "Not specified"}</td>
                            <td>{shift.status}</td>

                            {isManager && (
                                <td>
                                    <button onClick={() => handleEdit(shift)}>
                                        Edit
                                    </button>

                                    <button
                                        onClick={() => handleDelete(shift.id)}
                                    >
                                        Delete
                                    </button>
                                </td>
                            )}
                        </tr>
                    ))}

                    {shifts.length === 0 && (
                        <tr>
                            <td colSpan={isManager ? 7 : 5}>
                                No shifts found. 
                                {isManager && " Assign a new shift to get started."}
                            </td>
                        </tr>
                    )}
                </tbody>
            </table>

        </div>
    );
}

export default Shifts;