// import { useEffect, useState } from "react";
// import api from "../services/api";
// import { useAuth } from "../context/AuthContext";

// function Expenses() {
//     const [expenses, setExpenses] = useState([]);
//     const [error, setError] = useState("");
//     const { user } = useAuth();

//     const isManager = user?.role === "manager";

//     const loadExpenses = async () => {
//         try {
//             const url = isManager ? "/expenses/" : "/expenses/my";

//             const res = await api.get(url);
//             setExpenses(res.data);
//             setError("");
//         } catch (err) {
//             setError(err.response?.data?.detail || "Unable to load expenses");
//         }
//     };

//     useEffect(() => {
//         loadExpenses();
//     }, [user?.role]);

//     const updateExpense = async (id, action) => {
//         try {
//             await api.put(`/expenses/${id}/${action}`);
//             alert(`Expense ${action}d successfully`);
//             loadExpenses();
//         } catch (err) {
//             alert(err.response?.data?.detail || "Action failed");
//         }
//     };

//     return (
//         <div className="page">
//             <h2>{isManager ? "Expense Management" : "My Expenses"}</h2>

//             {error && <p className="error">{error}</p>}

//             <table>
//                 <thead>
//                     <tr>
//                         {isManager && <th>Employee ID</th>}
//                         <th>Category</th>
//                         <th>Description</th>
//                         <th>Amount</th>
//                         <th>Status</th>
//                         {isManager && <th>Action</th>}
//                     </tr>
//                 </thead>

//                 <tbody>
//                     {expenses.map((expense) => (
//                         <tr key={expense.id}>
//                             {isManager && <td>{expense.employee_id}</td>}
//                             <td>{expense.category}</td>
//                             <td>{expense.description}</td>
//                             <td>₹{expense.amount}</td>
//                             <td>{expense.status}</td>

//                             {isManager && (
//                                 <td>
//                                     {expense.status === "Pending" && (
//                                         <>
//                                             <button onClick={() =>
//                                                 updateExpense(expense.id, "approve")
//                                             }>
//                                                 Approve
//                                             </button>

//                                             <button onClick={() =>
//                                                 updateExpense(expense.id, "reject")
//                                             }>
//                                                 Reject
//                                             </button>
//                                         </>
//                                     )}
//                                 </td>
//                             )}
//                         </tr>
//                     ))}

//                     {expenses.length === 0 && (
//                         <tr>
//                             <td colSpan={isManager ? 6 : 4}>
//                                 No expenses found.
//                             </td>
//                         </tr>
//                     )}
//                 </tbody>
//             </table>
//         </div>
//     );
// }

// export default Expenses;





import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

function Expenses() {

    const { user } = useAuth();

    const isManager = user?.role?.toLowerCase() === "manager";

    const [expenses, setExpenses] = useState([]);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const [form, setForm] = useState({
        category: "",
        description: "",
        amount: "",
        receipt: null
    });


    // =================================
    // LOAD EXPENSES
    // =================================

    const loadExpenses = async () => {

        try {

            setLoading(true);

            const url = isManager ? "/expenses/" : "/expenses/my";

            const response = await api.get(url);

            setExpenses(response.data);
            setError("");

        } catch (err) {

            setError(
                err.response?.data?.detail || "Unable to load expenses"
            );

        } finally {

            setLoading(false);

        }
    };


    useEffect(() => {

        if (user) {
            loadExpenses();
        }

    }, [user?.role]);


    // =================================
    // HANDLE INPUT
    // =================================

    const handleChange = (e) => {

        const { name, value, files } = e.target;

        setForm({
            ...form,
            [name]: files ? files[0] : value
        });

    };


    // =================================
    // SUBMIT EXPENSE
    // =================================

    const submitExpense = async (e) => {

        e.preventDefault();

        try {

            const formData = new FormData();

            formData.append("category", form.category);
            formData.append("description", form.description);
            formData.append("amount", form.amount);

            if (form.receipt) {
                formData.append("receipt", form.receipt);
            }

            await api.post("/expenses/", formData);

            alert("Expense submitted successfully!");

            setForm({
                category: "",
                description: "",
                amount: "",
                receipt: null
            });

            e.target.reset();

            loadExpenses();

        } catch (err) {

            alert(
                err.response?.data?.detail || "Unable to submit expense"
            );

        }

    };


    // =================================
    // APPROVE / REJECT
    // =================================

    const updateExpense = async (id, action) => {

        try {

            await api.put(`/expenses/${id}/${action}`);

            alert(`Expense ${action}d successfully`);

            loadExpenses();

        } catch (err) {

            alert(
                err.response?.data?.detail || "Action failed"
            );

        }

    };


    // =================================
    // VIEW RECEIPT
    // =================================

    const viewReceipt = (receiptUrl) => {

        const baseURL = api.defaults.baseURL?.replace(/\/$/, "") || "";

        window.open(
            `${baseURL}${receiptUrl}`,
            "_blank",
            "noopener,noreferrer"
        );

    };


    return (

        <div className="page">

            <h2>
                {isManager ? "Expense Management" : "My Expenses"}
            </h2>


            {/* EMPLOYEE EXPENSE FORM */}

            {!isManager && (

                <div className="expense-form">

                    <h3>Add New Expense</h3>

                    <form onSubmit={submitExpense}>

                        <label>Category</label>

                        <select
                            name="category"
                            value={form.category}
                            onChange={handleChange}
                            required
                        >
                            <option value="">Select Category</option>
                            <option value="Travel">Travel</option>
                            <option value="Food">Food</option>
                            <option value="Accommodation">Accommodation</option>
                            <option value="Medical">Medical</option>
                            <option value="Other">Other</option>
                        </select>


                        <label>Description</label>

                        <textarea
                            name="description"
                            value={form.description}
                            onChange={handleChange}
                            placeholder="Enter expense details"
                            required
                        />


                        <label>Amount (₹)</label>

                        <input
                            type="number"
                            name="amount"
                            value={form.amount}
                            onChange={handleChange}
                            placeholder="Enter amount"
                            min="0.01"
                            step="0.01"
                            required
                        />


                        <label>Upload Receipt</label>

                        <input
                            type="file"
                            name="receipt"
                            accept=".pdf,.jpg,.jpeg,.png"
                            onChange={handleChange}
                        />

                        <small>
                            Allowed: PDF, JPG, JPEG, PNG (Maximum 5 MB)
                        </small>


                        <br /><br />

                        <button type="submit">
                            Submit Expense
                        </button>

                    </form>

                </div>

            )}


            {/* EXPENSE HISTORY */}

            <h3>
                {isManager ? "All Employee Expenses" : "Expense History"}
            </h3>

            {error && <p className="error">{error}</p>}

            {loading && <p>Loading expenses...</p>}


            <div className="table-container">

                <table>

                    <thead>

                        <tr>

                            {isManager && <th>Employee</th>}

                            <th>Category</th>
                            <th>Description</th>
                            <th>Amount</th>
                            <th>Receipt</th>
                            <th>Status</th>

                            {isManager && <th>Actions</th>}

                        </tr>

                    </thead>


                    <tbody>

                        {expenses.map((expense) => (

                            <tr key={expense.id}>

                                {isManager && (

                                    <td>
                                        {expense.employee_name || `Employee ${expense.employee_id}`}
                                    </td>

                                )}

                                <td>{expense.category}</td>

                                <td>{expense.description}</td>

                                <td>
                                    ₹{Number(expense.amount).toFixed(2)}
                                </td>


                                <td>

                                    {expense.receipt_url ? (

                                        <button
                                            type="button"
                                            onClick={() =>
                                                viewReceipt(expense.receipt_url)
                                            }
                                        >
                                            View Receipt
                                        </button>

                                    ) : (

                                        "No Receipt"

                                    )}

                                </td>


                                <td>{expense.status}</td>


                                {isManager && (

                                    <td>

                                        {expense.status === "Pending" ? (

                                            <>

                                                <button
                                                    onClick={() =>
                                                        updateExpense(expense.id, "approve")
                                                    }
                                                >
                                                    Approve
                                                </button>

                                                <button
                                                    onClick={() =>
                                                        updateExpense(expense.id, "reject")
                                                    }
                                                >
                                                    Reject
                                                </button>

                                            </>

                                        ) : (

                                            expense.status

                                        )}

                                    </td>

                                )}

                            </tr>

                        ))}


                        {!loading && expenses.length === 0 && (

                            <tr>

                                <td colSpan={isManager ? 7 : 5}>
                                    No expenses found.
                                </td>

                            </tr>

                        )}

                    </tbody>

                </table>

            </div>

        </div>

    );

}

export default Expenses;