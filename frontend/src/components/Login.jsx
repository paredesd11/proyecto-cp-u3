import React, { useState } from 'react';

const Login = ({ onLogin }) => {
    const [isRegistering, setIsRegistering] = useState(false);
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [successMsg, setSuccessMsg] = useState('');

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setSuccessMsg('');

        if (!username.trim() || !password.trim()) {
            setError('Por favor completa todos los campos');
            return;
        }

        setLoading(true);
        try {
            const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:';
            const host = window.location.hostname;
            const endpoint = isRegistering ? '/api/register' : '/api/login';
            const url = `${protocol}//${host}:8000${endpoint}`;

            console.log(`[Login] Intentando ${isRegistering ? 'registro' : 'login'} en: ${url}`);

            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify({ username, password }),
            });

            console.log(`[Login] Estado de respuesta: ${response.status}`);

            // Check if response is ok before parsing JSON
            let data;
            try {
                const text = await response.text();
                console.log(`[Login] Texto de respuesta: ${text}`);
                data = text ? JSON.parse(text) : {};
            } catch (parseError) {
                console.error('[Login] Error de análisis JSON:', parseError);
                throw new Error('Error al procesar la respuesta del servidor');
            }

            if (!response.ok) {
                const errorMsg = data.detail || data.message || `Error ${response.status}: ${response.statusText}`;
                throw new Error(errorMsg);
            }

            if (isRegistering) {
                setSuccessMsg('¡Cuenta creada! Por favor inicia sesión.');
                setIsRegistering(false);
                setPassword('');
            } else {
                onLogin(username);
            }

        } catch (err) {
            console.error('[Login] Error:', err);
            const isConnectionRefused = err.message === 'Failed to fetch' || err.name === 'TypeError';
            const friendlyMessage = isConnectionRefused
                ? 'No se puede conectar al servidor. Inicia el backend (puerto 8000). Ejecuta: python run_system.py'
                : (err.message || 'Error de conexión.');
            setError(friendlyMessage);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 font-sans p-4 overflow-hidden relative">

            {/* Background Effects */}
            <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
                <div className="absolute top-1/4 left-1/4 w-64 h-64 md:w-96 md:h-96 bg-blue-200/30 rounded-full blur-3xl animate-pulse"></div>
                <div className="absolute bottom-1/4 right-1/4 w-64 h-64 md:w-96 md:h-96 bg-purple-200/30 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '1s' }}></div>
            </div>

            <div className="w-full max-w-md relative z-10">
                <div className="bg-white/90 backdrop-blur-xl border border-gray-200 rounded-2xl md:rounded-3xl p-6 md:p-8 shadow-2xl transition-all duration-300">

                    {/* Logomark */}
                    <div className="flex flex-col items-center mb-8 md:mb-10">
                        <div className="w-12 h-12 md:w-16 md:h-16 rounded-xl md:rounded-2xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg mb-4 transform rotate-3 hover:rotate-6 transition-transform">
                            <svg className="w-6 h-6 md:w-8 md:h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                            </svg>
                        </div>
                        <h1 className="text-2xl md:text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-600 to-purple-600 tracking-tight">
                            FOCUS AI
                        </h1>
                        <p className="text-gray-600 text-xs md:text-sm mt-2">Monitoreo de Atención Inteligente</p>
                    </div>

                    {/* Tabs */}
                    <div className="flex bg-gray-100 p-1 rounded-xl mb-6 md:mb-8 relative">
                        <div
                            className={`absolute top-1 bottom-1 w-[calc(50%-4px)] bg-white rounded-lg transition-all duration-300 ease-out shadow-sm ${isRegistering ? 'left-[calc(50%+2px)]' : 'left-1'}`}
                        ></div>
                        <button
                            onClick={() => setIsRegistering(false)}
                            className={`flex-1 py-2 text-xs md:text-sm font-medium z-10 transition-colors ${!isRegistering ? 'text-gray-800' : 'text-gray-500 hover:text-gray-700'}`}
                        >
                            Ingresar
                        </button>
                        <button
                            onClick={() => setIsRegistering(true)}
                            className={`flex-1 py-2 text-xs md:text-sm font-medium z-10 transition-colors ${isRegistering ? 'text-gray-800' : 'text-gray-500 hover:text-gray-700'}`}
                        >
                            Crear Cuenta
                        </button>
                    </div>

                    {/* Form */}
                    <form onSubmit={handleSubmit} className="space-y-4 md:space-y-5">
                        <div className="space-y-3 md:space-y-4">
                            <div className="relative group">
                                <label className="text-xs font-semibold text-gray-600 uppercase tracking-wider mb-1 block pl-1 group-focus-within:text-blue-600 transition-colors">Usuario</label>
                                <input
                                    type="text"
                                    value={username}
                                    onChange={(e) => setUsername(e.target.value)}
                                    className="w-full px-4 py-2.5 md:py-3 bg-gray-50 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all text-gray-800 placeholder-gray-400 group-hover:bg-gray-100"
                                    placeholder="Nombre de usuario"
                                    required
                                />
                            </div>

                            <div className="relative group">
                                <label className="text-xs font-semibold text-gray-600 uppercase tracking-wider mb-1 block pl-1 group-focus-within:text-blue-600 transition-colors">Contraseña</label>
                                <input
                                    type="password"
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    className="w-full px-4 py-2.5 md:py-3 bg-gray-50 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all text-gray-800 placeholder-gray-400 group-hover:bg-gray-100"
                                    placeholder="••••••••"
                                    required
                                />
                            </div>
                        </div>

                        {error && (
                            <div className="bg-red-50 border border-red-200 text-red-700 text-xs px-4 py-3 rounded-lg flex items-center gap-2">
                                <svg className="w-4 h-4 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                                </svg>
                                {error}
                            </div>
                        )}

                        {successMsg && (
                            <div className="bg-green-50 border border-green-200 text-green-700 text-xs px-4 py-3 rounded-lg flex items-center gap-2">
                                <svg className="w-4 h-4 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                                </svg>
                                {successMsg}
                            </div>
                        )}

                        <button
                            type="submit"
                            disabled={loading}
                            className="w-full py-3 md:py-3.5 rounded-xl font-bold text-xs md:text-sm uppercase tracking-wide transition-all duration-300 transform active:scale-[0.98] shadow-lg mt-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                        >
                            {loading && <svg className="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>}
                            {isRegistering ? 'Crear Cuenta' : 'Iniciar Sesión'}
                        </button>
                    </form>
                </div>

                <div className="text-center mt-4 md:mt-6 text-gray-500 text-xs space-y-1">
                    <p>© 2024 Sistema de Atención. Seguro y Cifrado.</p>
                    <p className="text-gray-400">Backend debe estar en ejecución (puerto 8000).</p>
                </div>
            </div>
        </div>
    );
};

export default Login;
