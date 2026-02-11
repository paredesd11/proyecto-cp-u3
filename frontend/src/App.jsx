import React, { useState } from 'react';
import Login from './components/Login';
import AttentionMonitor from './components/AttentionMonitor';

function App() {
    const [username, setUsername] = useState(null);

    const handleLogin = (user) => {
        setUsername(user);
        console.log("Logged in as:", user);
    };

    const handleLogout = () => {
        setUsername(null);
        console.log("Logged out");
    };

    return (
        <div className="App">
            {/* 
         Simple Condition Routing:
         If no username -> Show Login
         If username -> Show Monitor 
      */}
            {!username ? (
                <Login onLogin={handleLogin} />
            ) : (
                <AttentionMonitor username={username} onLogout={handleLogout} />
            )}
        </div>
    );
}

export default App;
