import { useEffect, useState } from "react";
import api from "../services/api";

function Notifications() {
    const [notifications, setNotifications] = useState([]);

    const loadNotifications = () => {
        api.get("/notifications/my")
            .then((res) => setNotifications(res.data))
            .catch(console.log);
    };

    useEffect(() => {
        loadNotifications();
    }, []);

    const markRead = async (id) => {
        try {
            await api.put(`/notifications/${id}/read`);
            loadNotifications();
        } catch (err) {
            console.log(err);
        }
    };

    // return (
    //     <div className="page">
    //         <h2>Notifications</h2>

    //         {notifications.map((notification) => (
    //             <div className="notification-card" key={notification.id}>
    //                 <h4>{notification.title}</h4>
    //                 <p>{notification.message}</p>

    //                 {!notification.is_read && (
    //                     <button onClick={() => markRead(notification.id)}>
    //                         Mark as Read
    //                     </button>
    //                 )}
    //             </div>
    //         ))}
    //     </div>
    // );

    return (
    <div className="page">
        <h2>Notifications</h2>

        {notifications.length === 0 && (
            <p>No notifications available.</p>
        )}

        {notifications.map((notification) => (
            <div className="notification-card" key={notification.id}>
                <h4>{notification.title}</h4>

                <p>{notification.message}</p>

                <p>
                    {notification.is_read ? "Read" : "Unread"}
                </p>

                {!notification.is_read && (
                    <button onClick={() => markRead(notification.id)}>
                        Mark as Read
                    </button>
                )}
            </div>
        ))}
    </div>
);
}

export default Notifications;