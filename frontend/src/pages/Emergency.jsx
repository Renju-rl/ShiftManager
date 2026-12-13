import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

function Emergency() {
    const { user } = useAuth();

    const [shifts, setShifts] = useState([]);
    const [requests, setRequests] = useState([]);
    const [shiftId, setShiftId] = useState("");
    const [reason, setReason] = useState("");
    const [message, setMessage] = useState("");

    const isManager = user?.role?.toLowerCase() === "manager";

    useEffect(() => {
        if (isManager) {
            loadRequests();
        } else {
            loadShifts();
        }
    }, [isManager]);

    // Load employee shifts
    const loadShifts = async () => {
        try {
            const response = await api.get("/shifts/my");
            setShifts(response.data);
            setMessage("");
        } catch (err) {
            setMessage("Unable to load your shifts");
        }
    };

    // Load manager emergency requests
    const loadRequests = async () => {
        try {
            const response = await api.get("/shifts/emergency/requests");
            setRequests(response.data);
            setMessage("");
        } catch (err) {
            setMessage(
                err.response?.data?.detail ||
                "Unable to load emergency requests"
            );
        }
    };

    // Employee submits emergency request
    const submitEmergency = async (e) => {
        e.preventDefault();

        try {
            await api.post(`/shifts/${shiftId}/emergency`, { reason });

            setMessage("Emergency request submitted successfully!");
            setShiftId("");
            setReason("");
        } catch (err) {
            setMessage(
                err.response?.data?.detail ||
                "Unable to submit emergency request"
            );
        }
    };

    // Manager approves request
    const approveRequest = async (request) => {
        if (!request.selectedEmployeeId) {
            alert("Please select a replacement employee");
            return;
        }

        try {
            await api.post(
                `/shifts/emergency/${request.id}/approve`,
                {
                    employee_id: Number(request.selectedEmployeeId)
                }
            );

            alert("Emergency request approved!");
            loadRequests();
        } catch (err) {
            alert(
                err.response?.data?.detail ||
                "Unable to approve request"
            );
        }
    };

    // Manager rejects request
    const rejectRequest = async (requestId) => {
        const rejectionReason = prompt("Enter rejection reason:");

        if (rejectionReason === null) return;

        try {
            await api.post(
                `/shifts/emergency/${requestId}/reject`,
                { reason: rejectionReason }
            );

            alert("Emergency request rejected!");
            loadRequests();
        } catch (err) {
            alert(
                err.response?.data?.detail ||
                "Unable to reject request"
            );
        }
    };

    // MANAGER PAGE
    if (isManager) {
        return (
            <div className="page emergency-page">

                <div className="emergency-header">
                    <div>
                        <h2>Emergency Requests</h2>
                        <p>Manage employee emergency shift requests.</p>
                    </div>

                    <button onClick={loadRequests} className="refresh-btn">
                        Refresh Requests
                    </button>
                </div>

                {message && <p>{message}</p>}

                {requests.length === 0 ? (
                    <div className="empty-message">
                        No emergency requests available.
                    </div>
                ) : (
                    <div className="emergency-list">
                        {requests.map((request) => {
                            const requestId = request.id || request._id;

                            return (
                                <div className="emergency-card" key={requestId}>

                                    <div className="emergency-card-header">
                                        <h3>Emergency Request</h3>

                                        <span className={`status-badge ${
                                            request.status === "Pending"
                                                ? "pending"
                                                : request.status === "Approved"
                                                    ? "approved"
                                                    : request.status === "Rejected"
                                                        ? "rejected"
                                                        : "no-candidate"
                                        }`}>
                                            {request.status}
                                        </span>
                                    </div>

                                    <div className="emergency-details">
                                        <div>
                                            <label>Request ID</label>
                                            <p>{requestId}</p>
                                        </div>

                                        <div>
                                            <label>Employee ID</label>
                                            <p>{request.requested_by}</p>
                                        </div>

                                        <div>
                                            <label>Shift ID</label>
                                            <p>{request.shift_id}</p>
                                        </div>
                                    </div>

                                    <div className="emergency-reason">
                                        <label>Reason</label>
                                        <p>{request.reason}</p>
                                    </div>

                                    {request.candidates?.length > 0 && (
                                        <div className="replacement-section">
                                            <label>Select Replacement Employee</label>

                                            <select
                                                value={request.selectedEmployeeId || ""}
                                                onChange={(e) => {
                                                    setRequests((previous) =>
                                                        previous.map((item) =>
                                                            (item.id || item._id) === requestId
                                                                ? {
                                                                    ...item,
                                                                    selectedEmployeeId: e.target.value
                                                                }
                                                                : item
                                                        )
                                                    );
                                                }}
                                            >
                                                <option value="">Select Employee</option>

                                                {request.candidates.map((candidate) => (
                                                    <option
                                                        key={candidate.employee_id}
                                                        value={candidate.employee_id}
                                                    >
                                                        {/* Employee {candidate.employee_id} */}
                                                        {candidate.employee_name}
                                                    </option>
                                                ))}
                                            </select>
                                        </div>
                                    )}

                                    {request.status === "No Candidate" && (
                                        <p className="no-candidate-message">
                                            No eligible replacement employee found.
                                        </p>
                                    )}

                                    {request.status === "Pending" && (
                                        <div className="emergency-actions">
                                            <button
                                                className="approve-btn"
                                                onClick={() => approveRequest({
                                                    ...request,
                                                    id: requestId
                                                })}
                                                disabled={!request.candidates?.length}
                                            >
                                                Approve
                                            </button>

                                            <button
                                                className="reject-btn"
                                                onClick={() => rejectRequest(requestId)}
                                            >
                                                Reject
                                            </button>
                                        </div>
                                    )}

                                    {request.status === "No Candidate" && (
                                        <div className="emergency-actions">
                                            <button className="approve-btn" disabled>
                                                Approve
                                            </button>

                                            <button
                                                className="reject-btn"
                                                onClick={() => rejectRequest(requestId)}
                                            >
                                                Reject
                                            </button>
                                        </div>
                                    )}

                                </div>
                            );
                        })}
                    </div>
                )}
            </div>
        );
    }

    // EMPLOYEE PAGE
    return (
        <div className="page">
            <h2>Emergency Shift Request</h2>

            <form className="form-card" onSubmit={submitEmergency}>
                <label>Select Shift</label>

                <select
                    value={shiftId}
                    onChange={(e) => setShiftId(e.target.value)}
                    required
                >
                    <option value="">Select your shift</option>

                    {shifts.map((shift) => (
                        <option key={shift.id} value={shift.id}>
                            Shift {shift.id} - {shift.shift_date}
                            ({shift.start_time} - {shift.end_time})
                        </option>
                    ))}
                </select>

                <label>Reason</label>

                <textarea
                    value={reason}
                    onChange={(e) => setReason(e.target.value)}
                    placeholder="Enter your emergency reason"
                    required
                />

                <button type="submit" disabled={!shifts.length}>
                    Submit Emergency
                </button>

                {message && <p>{message}</p>}

                {shifts.length === 0 && (
                    <p>No assigned shifts available.</p>
                )}
            </form>
        </div>
    );
}

export default Emergency;