import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

function Dashboard() {

    const { user } = useAuth();

    const [data, setData] = useState({});
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(true);

    const [selectedDepartment, setSelectedDepartment] = useState(null);

    const isManager = user?.role?.toLowerCase() === "manager";


    // ==================================
    // LOAD DASHBOARD
    // ==================================

    const loadDashboard = async () => {

        try {

            setLoading(true);

            const url = isManager
                ? "/dashboard/manager"
                : "/dashboard/employee";

            const response = await api.get(url);

            setData(response.data);
            setSelectedDepartment(null);
            setError("");

        } catch (err) {

            setError(
                err.response?.data?.detail ||
                "Unable to load dashboard"
            );

        } finally {

            setLoading(false);

        }
    };


    useEffect(() => {

        if (user) {
            loadDashboard();
        }

    }, [user?.role]);


    if (loading) {
        return <div className="page">Loading dashboard...</div>;
    }

    if (error) {
        return <div className="page error">{error}</div>;
    }


    // ==================================
    // DASHBOARD CARDS
    // ==================================

    const managerCards = [
        ["Total Employees", data.total_employees],
        ["Available Employees", data.available_employees],
        ["Today's Shifts", data.today_shifts],
        ["Pending Leaves", data.pending_leaves],
        ["Employees on Leave", data.employees_on_leave],
        ["Pending Expenses", data.pending_expenses],
        ["Pending Emergencies", data.pending_emergencies]
    ];

    // const employeeCards = [
    //     ["Upcoming Shifts", data.upcoming_shifts],
    //     ["Total Leave Requests", data.total_leave_requests],
    //     ["Total Expense Claims", data.total_expense_claims],
    //     ["Pending Leaves", data.pending_leaves],
    //     ["Pending Expenses", data.pending_expenses]
    // ];
    const employeeCards = [
        ["Upcoming Shifts", data.upcoming_shifts],
        ["Total Leave Requests", data.total_leave_requests],
        ["Total Expense Claims", data.total_expense_claims],
        ["Remaining Leaves", data.remaining_leaves],
        ["Pending Expenses", data.pending_expenses]
    ];

    const cards = isManager ? managerCards : employeeCards;


    return (

        <div className="page dashboard-page">

            {/* HEADER */}

            <div className="page-header">

                <div>

                    <h2>
                        {isManager
                            ? "Manager Dashboard"
                            : "Employee Dashboard"}
                    </h2>

                    {!isManager && (
                        <p>Welcome, {data.employee_name}</p>
                    )}

                </div>

                <button onClick={loadDashboard}>
                    Refresh
                </button>

            </div>


            {data.message ? (

                <p>{data.message}</p>

            ) : (

                <>

                    {/* DASHBOARD CARDS */}

                    <div className="dashboard-grid">

                        {cards.map(([title, value]) => (

                            <div
                                className="dashboard-card"
                                key={title}
                            >

                                <h4>{title}</h4>

                                <h2>{value ?? 0}</h2>

                            </div>

                        ))}

                    </div>


                    {/* DEPARTMENT CATEGORIES */}

                    {isManager && (

                        <div className="department-section">

                            <h2>Employee Categories</h2>

                            <p>
                                Employees grouped by department
                            </p>


                            <div className="dashboard-grid">

                                {data.department_categories?.map(
                                    (category) => (

                                        <div
                                            className="dashboard-card"
                                            key={category.department}
                                        >

                                            <h3>
                                                {category.department}
                                            </h3>

                                            <h2>
                                                {category.total_employees}
                                            </h2>

                                            <p>Total Employees</p>

                                            <button
                                                onClick={() =>
                                                    setSelectedDepartment(
                                                        selectedDepartment === category.department
                                                            ? null
                                                            : category.department
                                                    )
                                                }
                                            >

                                                {selectedDepartment === category.department
                                                    ? "Hide Employees"
                                                    : "View Employees"}

                                            </button>

                                        </div>

                                    )
                                )}

                            </div>


                            {/* SELECTED DEPARTMENT EMPLOYEES */}

                            {selectedDepartment && (

                                <div className="department-employees">

                                    <h3>
                                        {selectedDepartment} Employees
                                    </h3>

                                    <table>

                                        <thead>

                                            <tr>
                                                <th>Name</th>
                                                <th>Designation</th>
                                                <th>Phone</th>
                                                <th>Skills</th>
                                                <th>Availability</th>
                                            </tr>

                                        </thead>

                                        <tbody>

                                            {data.department_categories
                                                ?.find(
                                                    item =>
                                                        item.department === selectedDepartment
                                                )
                                                ?.employees.map(employee => (

                                                    <tr key={employee.id}>

                                                        <td>{employee.name}</td>

                                                        <td>
                                                            {employee.designation || "N/A"}
                                                        </td>

                                                        <td>
                                                            {employee.phone || "N/A"}
                                                        </td>

                                                        <td>
                                                            {employee.skills || "N/A"}
                                                        </td>

                                                        <td>
                                                            {employee.availability
                                                                ? "Available"
                                                                : "Unavailable"}
                                                        </td>

                                                    </tr>

                                                ))}

                                        </tbody>

                                    </table>

                                </div>

                            )}

                        </div>

                    )}

                </>

            )}

        </div>

    );

}

export default Dashboard;