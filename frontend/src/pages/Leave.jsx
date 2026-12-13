// import { useEffect, useState } from "react";
// import api from "../services/api";
// import { useAuth } from "../context/AuthContext";

// function Leave() {

//     const { user } = useAuth();

//     const isManager = user?.role?.toLowerCase() === "manager";

//     const [leaves, setLeaves] = useState([]);
//     const [startDate, setStartDate] = useState("");
//     const [endDate, setEndDate] = useState("");
//     const [reason, setReason] = useState("");
//     const [error, setError] = useState("");

//     const loadLeaves = async () => {
//         try {
//             const url = isManager ? "/leaves/" : "/leaves/my";

//             const response = await api.get(url);

//             setLeaves(response.data);
//             setError("");
//         } catch (err) {
//             setError(
//                 err.response?.data?.detail ||
//                 "Unable to load leave requests"
//             );
//         }
//     };

//     useEffect(() => {
//         loadLeaves();
//     }, [user?.role]);

//     // Employee applies for leave
//     const applyLeave = async (e) => {
//         e.preventDefault();

//         try {
//             await api.post("/leaves/", {
//                 start_date: startDate,
//                 end_date: endDate,
//                 reason: reason
//             });

//             alert("Leave request submitted successfully!");

//             setStartDate("");
//             setEndDate("");
//             setReason("");

//             loadLeaves();

//         } catch (err) {
//             alert(
//                 err.response?.data?.detail ||
//                 "Unable to apply for leave"
//             );
//         }
//     };

//     // Manager approves or rejects leave
//     const updateLeave = async (id, action) => {

//         try {
//             await api.put(`/leaves/${id}/${action}`);

//             alert(`Leave ${action}d successfully!`);

//             loadLeaves();

//         } catch (err) {
//             alert(
//                 err.response?.data?.detail ||
//                 "Unable to update leave"
//             );
//         }
//     };

//     return (
//         <div className="page">

//             <h2>
//                 {isManager
//                     ? "Leave Management"
//                     : "My Leave Requests"}
//             </h2>

//             {error && <p className="error">{error}</p>}

//             {!isManager && (
//                 <div className="form-card">

//                     <h3>Apply for Leave</h3>

//                     <form onSubmit={applyLeave}>

//                         <label>Start Date</label>

//                         <input
//                             type="date"
//                             value={startDate}
//                             onChange={(e) => setStartDate(e.target.value)}
//                             required
//                         />

//                         <label>End Date</label>

//                         <input
//                             type="date"
//                             value={endDate}
//                             onChange={(e) => setEndDate(e.target.value)}
//                             min={startDate}
//                             required
//                         />

//                         <label>Reason</label>

//                         <textarea
//                             value={reason}
//                             onChange={(e) => setReason(e.target.value)}
//                             placeholder="Enter your leave reason"
//                             required
//                         />

//                         <button type="submit">
//                             Submit Leave Request
//                         </button>

//                     </form>
//                 </div>
//             )}

//             <h3>{isManager ? "Employee Leave Requests" : "Leave History"}</h3>

//             <div className="table-container">

//                 <table>

//                     <thead>
//                         <tr>
//                             {isManager && <th>Employee ID</th>}

//                             <th>Start Date</th>
//                             <th>End Date</th>
//                             <th>Reason</th>
//                             <th>Status</th>

//                             {isManager && <th>Action</th>}
//                         </tr>
//                     </thead>

//                     <tbody>

//                         {leaves.map((leave) => (

//                             <tr key={leave.id}>

//                                 {isManager && (
//                                     <td>{leave.employee_id}</td>
//                                 )}

//                                 <td>{leave.start_date}</td>
//                                 <td>{leave.end_date}</td>
//                                 <td>{leave.reason}</td>
//                                 <td>{leave.status}</td>

//                                 {isManager && (
//                                     <td>
//                                         {leave.status === "Pending" && (
//                                             <>
//                                                 <button
//                                                     onClick={() =>
//                                                         updateLeave(leave.id, "approve")
//                                                     }
//                                                 >
//                                                     Approve
//                                                 </button>

//                                                 <button
//                                                     onClick={() =>
//                                                         updateLeave(leave.id, "reject")
//                                                     }
//                                                 >
//                                                     Reject
//                                                 </button>
//                                             </>
//                                         )}
//                                     </td>
//                                 )}

//                             </tr>

//                         ))}

//                         {leaves.length === 0 && (
//                             <tr>
//                                 <td colSpan={isManager ? 6 : 4}>
//                                     No leave requests found.
//                                 </td>
//                             </tr>
//                         )}

//                     </tbody>

//                 </table>

//             </div>

//         </div>
//     );
// }

// export default Leave;



import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

function Leave() {

    const { user } = useAuth();

    const isManager = user?.role?.toLowerCase() === "manager";

    const [leaves, setLeaves] = useState([]);
    const [balance, setBalance] = useState({
        total_leaves: 4,
        used_leaves: 0,
        pending_leave_days: 0,
        remaining_leaves: 4
    });

    const [startDate, setStartDate] = useState("");
    const [endDate, setEndDate] = useState("");
    const [reason, setReason] = useState("");
    const [error, setError] = useState("");

    const loadLeaves = async () => {

        try {

            const url = isManager ? "/leaves/" : "/leaves/my";

            const response = await api.get(url);

            setLeaves(response.data);
            setError("");

        } catch (err) {

            setError(
                err.response?.data?.detail ||
                "Unable to load leave requests"
            );

        }
    };


    const loadBalance = async () => {

        if (isManager) return;

        try {

            const response = await api.get("/leaves/balance");

            setBalance(response.data);

        } catch (err) {

            console.error("Unable to load leave balance", err);

        }
    };


    const refreshData = async () => {
        await Promise.all([
            loadLeaves(),
            loadBalance()
        ]);
    };


    useEffect(() => {

        if (user) {
            refreshData();
        }

    }, [user?.role]);


    // EMPLOYEE APPLY LEAVE

    const applyLeave = async (e) => {

        e.preventDefault();

        try {

            await api.post("/leaves/", {
                start_date: startDate,
                end_date: endDate,
                reason: reason
            });

            alert("Leave request submitted successfully!");

            setStartDate("");
            setEndDate("");
            setReason("");

            await refreshData();

        } catch (err) {

            alert(
                err.response?.data?.detail ||
                "Unable to apply for leave"
            );

        }
    };


    // MANAGER APPROVE / REJECT

    const updateLeave = async (id, action) => {

        try {

            await api.put(`/leaves/${id}/${action}`);

            alert(`Leave ${action}d successfully!`);

            await refreshData();

        } catch (err) {

            alert(
                err.response?.data?.detail ||
                "Unable to update leave"
            );

        }
    };


    return (

        <div className="page">

            <h2>
                {isManager
                    ? "Leave Management"
                    : "My Leave Requests"}
            </h2>


            {error && <p className="error">{error}</p>}


            {!isManager && (

                <>

                    {/* LEAVE BALANCE */}

                    <div className="dashboard-grid">

                        <div className="dashboard-card">
                            <h4>Total Leaves</h4>
                            <h2>{balance.total_leaves}</h2>
                        </div>

                        <div className="dashboard-card">
                            <h4>Used Leaves</h4>
                            <h2>{balance.used_leaves}</h2>
                        </div>

                        <div className="dashboard-card">
                            <h4>Remaining Leaves</h4>
                            <h2>{balance.remaining_leaves}</h2>
                        </div>

                    </div>


                    {/* APPLY LEAVE */}

                    <div className="form-card">

                        <h3>Apply for Leave</h3>

                        {balance.remaining_leaves > 0 ? (

                            <form onSubmit={applyLeave}>

                                <label>Start Date</label>

                                <input
                                    type="date"
                                    value={startDate}
                                    min={new Date().toISOString().split("T")[0]}
                                    onChange={(e) => setStartDate(e.target.value)}
                                    required
                                />


                                <label>End Date</label>

                                <input
                                    type="date"
                                    value={endDate}
                                    min={startDate || new Date().toISOString().split("T")[0]}
                                    onChange={(e) => setEndDate(e.target.value)}
                                    required
                                />


                                <label>Reason</label>

                                <textarea
                                    value={reason}
                                    onChange={(e) => setReason(e.target.value)}
                                    placeholder="Enter your leave reason"
                                    required
                                />


                                <button type="submit">
                                    Submit Leave Request
                                </button>

                            </form>

                        ) : (

                            <p>
                                You have used all your available leave days.
                            </p>

                        )}

                    </div>

                </>

            )}


            <h3>
                {isManager
                    ? "Employee Leave Requests"
                    : "Leave History"}
            </h3>


            <div className="table-container">

                <table>

                    <thead>

                        <tr>

                            {isManager && <th>Employee ID</th>}

                            <th>Start Date</th>
                            <th>End Date</th>
                            <th>Reason</th>
                            <th>Status</th>

                            {isManager && <th>Action</th>}

                        </tr>

                    </thead>


                    <tbody>

                        {leaves.map((leave) => (

                            <tr key={leave.id}>

                                {isManager && (
                                    <td>{leave.employee_id}</td>
                                )}

                                <td>{leave.start_date}</td>
                                <td>{leave.end_date}</td>
                                <td>{leave.reason}</td>
                                <td>{leave.status}</td>

                                {isManager && (

                                    <td>

                                        {leave.status === "Pending" && (

                                            <>

                                                <button
                                                    onClick={() =>
                                                        updateLeave(leave.id, "approve")
                                                    }
                                                >
                                                    Approve
                                                </button>

                                                <button
                                                    onClick={() =>
                                                        updateLeave(leave.id, "reject")
                                                    }
                                                >
                                                    Reject
                                                </button>

                                            </>

                                        )}

                                    </td>

                                )}

                            </tr>

                        ))}


                        {leaves.length === 0 && (

                            <tr>

                                <td colSpan={isManager ? 6 : 4}>
                                    No leave requests found.
                                </td>

                            </tr>

                        )}

                    </tbody>

                </table>

            </div>

        </div>

    );

}

export default Leave;