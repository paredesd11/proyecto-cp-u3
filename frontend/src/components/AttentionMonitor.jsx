import React, { useState, useEffect } from 'react';
import useWebSocket from 'react-use-websocket';
import RatingModal from './RatingModal';

const AttentionMonitor = ({ username, onLogout }) => {
    // Dynamic WebSocket URL
    const getWebSocketUrl = () => {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const host = window.location.hostname;
        const port = '8000';
        return `${protocol}//${host}:${port}/ws`;
    };

    const [socketUrl] = useState(getWebSocketUrl());
    const [imageSrc, setImageSrc] = useState(null);
    const [status, setStatus] = useState('CONECTANDO...');
    const [showRatingModal, setShowRatingModal] = useState(false);
    const [reportNumber, setReportNumber] = useState(null);

    const { lastJsonMessage, readyState } = useWebSocket(socketUrl, {
        shouldReconnect: () => true,
        reconnectAttempts: 10,
        reconnectInterval: 3000,
    });

    // Actualizar imagen y estado cuando llegan datos del WebSocket
    useEffect(() => {
        if (lastJsonMessage) {
            console.log('[WS] Mensaje recibido:', lastJsonMessage);
            if (lastJsonMessage.frame) {
                setImageSrc(`data:image/jpeg;base64,${lastJsonMessage.frame}`);
            }
            if (lastJsonMessage.status) {
                setStatus(lastJsonMessage.status);
            }
        }
    }, [lastJsonMessage]);

    const handleEndSession = async () => {
        try {
            const protocol = window.location.protocol === 'https:' ? 'https:' : 'http:';
            const host = window.location.hostname;
            await fetch(`${protocol}//${host}:8000/api/session/end`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: username }),
            });
            // Show rating modal instead of logging out immediately
            setShowRatingModal(true);
        } catch (error) {
            console.error("Error al cerrar sesión:", error);
            setShowRatingModal(true);
        }
    };

    const handleRatingSubmitted = (reportNum) => {
        setReportNumber(reportNum);
        // Wait a moment to show the report number, then logout
        setTimeout(() => {
            onLogout();
        }, 2000);
    };

    const handleCloseRating = () => {
        setShowRatingModal(false);
        onLogout();
    };

    // Styling Logic based on States
    const getStatusStyle = () => {
        switch (status) {
            case 'ATENTO':
                return {
                    bg: 'bg-green-500',
                    border: 'border-green-400',
                    text: 'text-white',
                    glow: 'shadow-[0_0_30px_rgba(34,197,94,0.4)]'
                };
            case 'DORMIDO':
                return {
                    bg: 'bg-red-500',
                    border: 'border-red-400',
                    text: 'text-white',
                    glow: 'shadow-[0_0_30px_rgba(239,68,68,0.5)] animate-pulse'
                };
            case 'DISTRAIDO':
                return {
                    bg: 'bg-yellow-500',
                    border: 'border-yellow-400',
                    text: 'text-white',
                    glow: 'shadow-[0_0_30px_rgba(234,179,8,0.4)]'
                };
            case 'ERROR IA':
                return {
                    bg: 'bg-gray-500',
                    border: 'border-gray-400',
                    text: 'text-white',
                    glow: 'shadow-[0_0_30px_rgba(107,114,128,0.4)]'
                };
            default:
                return {
                    bg: 'bg-blue-500',
                    border: 'border-blue-400',
                    text: 'text-white',
                    glow: 'shadow-[0_0_30px_rgba(59,130,246,0.4)]'
                };
        }
    };

    const style = getStatusStyle();

    return (
        <>
            <div className="flex flex-col h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 overflow-hidden font-sans relative">
                {/* Header */}
                <div className="w-full z-20 flex justify-between items-center p-4 md:p-6 bg-white/80 backdrop-blur-md border-b border-gray-200 shadow-sm">
                    <div className="flex items-center gap-2 md:gap-3">
                        <div className="w-8 h-8 md:w-10 md:h-10 rounded-full bg-gradient-to-tr from-blue-500 to-purple-600 flex items-center justify-center font-bold text-white shadow-lg text-sm md:text-base">
                            {username ? username[0].toUpperCase() : 'U'}
                        </div>
                        <div>
                            <h2 className="text-gray-800 font-bold text-sm md:text-lg leading-tight">{username}</h2>
                            <p className="text-gray-500 text-xs">Sesión Activa</p>
                        </div>
                    </div>

                    <button
                        onClick={handleEndSession}
                        className="px-3 py-1.5 md:px-4 md:py-2 bg-red-500 hover:bg-red-600 text-white border border-red-600 rounded-lg transition-all text-xs md:text-sm font-semibold shadow-md hover:shadow-lg"
                    >
                        Finalizar
                    </button>
                </div>

                {/* Main Content */}
                <div className="flex-1 flex flex-col items-center justify-center p-2 md:p-4 overflow-auto">
                    {/* Video Container */}
                    <div className={`relative w-full max-w-7xl aspect-video rounded-xl md:rounded-2xl overflow-hidden border-4 ${style.border} ${style.glow} transition-all duration-500 bg-gray-900 shadow-2xl`}>
                        {imageSrc ? (
                            <img
                                src={imageSrc}
                                alt="Transmisión en Vivo"
                                className="w-full h-full object-cover"
                            />
                        ) : (
                            <div className="flex flex-col items-center justify-center h-full text-gray-400 animate-pulse">
                                <svg className="w-8 h-8 md:w-12 md:h-12 mb-2 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
                                </svg>
                                <span className="text-xs md:text-sm font-medium">Estableciendo conexión...</span>
                            </div>
                        )}

                        {/* Overlay Status Badge */}
                        <div className="absolute bottom-3 md:bottom-6 left-1/2 transform -translate-x-1/2 w-full px-2 flex justify-center">
                            <div className={`px-4 py-1.5 md:px-8 md:py-2 rounded-full backdrop-blur-md bg-opacity-95 font-black text-sm md:text-xl lg:text-2xl tracking-wider shadow-lg transition-colors duration-300 ${style.bg} ${style.text} max-w-xs md:max-w-none`}>
                                <div className="text-center">{status}</div>
                            </div>
                        </div>
                    </div>

                    {/* Report Number Display */}
                    {reportNumber && (
                        <div className="mt-4 px-4 py-2 bg-green-100 border border-green-300 rounded-lg text-green-800 text-sm md:text-base font-medium">
                            ✓ Reporte guardado: {reportNumber}
                        </div>
                    )}
                </div>
            </div>

            {/* Rating Modal */}
            {showRatingModal && (
                <RatingModal
                    username={username}
                    onClose={handleCloseRating}
                    onRatingSubmitted={handleRatingSubmitted}
                />
            )}
        </>
    );
};

export default AttentionMonitor;
