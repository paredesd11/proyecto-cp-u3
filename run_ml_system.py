"""
Script para ejecutar el sistema ML independiente
NO modifica run_system.py existente
"""
import subprocess
import time
import sys
import os

def main():
    print("\n" + "="*70)
    print("   🚀 INICIANDO SISTEMA ML DE ENTRENAMIENTO")
    print("="*70)
    
    print("\n📋 Verificando requisitos...")
    
    # Verificar que existe logs/ con datos
    if not os.path.exists('logs'):
        print("\n❌ ERROR: No existe carpeta 'logs/'")
        print("   Ejecuta el sistema principal primero para generar datos:")
        print("   python run_system.py\n")
        return
    
    # Contar sesiones
    import glob
    sessions = glob.glob('logs/session_*.csv')
    if not sessions:
        print("\n⚠️ ADVERTENCIA: No hay sesiones grabadas en logs/")
        print("   Ejecuta el sistema principal y graba algunas sesiones primero.\n")
    else:
        print(f"   ✓ Encontradas {len(sessions)} sesiones")
    
    # Iniciar ML Backend
    print("\n🔧 [1/2] Iniciando ML Backend API (puerto 8001)...")
    try:
        ml_backend = subprocess.Popen(
            [sys.executable, 'ml_backend/server.py'],
            cwd=os.getcwd()
        )
        time.sleep(3)  # Esperar a que inicie
        print("   ✓ ML Backend iniciado")
    except Exception as e:
        print(f"   ❌ Error iniciando ML Backend: {e}")
        return
    
    # Abrir Dashboard Admin
    print("\n🌐 [2/2] Abriendo Admin Dashboard...")
    print(f"   → Dashboard: file://{os.path.abspath('admin_dashboard/login.html')}")
    
    # Intentar abrir navegador
    try:
        import webbrowser
        dashboard_path = f"file:///{os.path.abspath('admin_dashboard/login.html').replace(chr(92), '/')}"
        webbrowser.open(dashboard_path)
        print("   ✓ Dashboard abierto en navegador")
    except:
        print("   ⚠️ No se pudo abrir automáticamente")
    
    print("\n" + "="*70)
    print("   ✅ SISTEMA ML EJECUTÁNDOSE")
    print("="*70)
    
    print("\n📍 URLs Activas:")
    print(f"   • ML Backend API: http://localhost:8001")
    print(f"   • API Docs: http://localhost:8001/docs")
    print(f"   • Admin Dashboard: file:///{os.path.abspath('admin_dashboard/login.html').replace(chr(92), '/')}")
    
    print("\n🔐 Credenciales Admin:")
    print("   Usuario: admin")
    print("   Contraseña: admin123")
    
    print("\n💡 Comandos útiles:")
    print("   • Entrenar modelo: Usa el dashboard o ejecuta 'python ml_system/train_model.py'")
    print("   • Ver métricas: Accede a http://localhost:8001/docs")
    
    print("\n" + "="*70)
    print("   Presiona Ctrl+C para detener")
    print("="*70 + "\n")
    
    try:
        ml_backend.wait()
    except KeyboardInterrupt:
        print("\n\n⏹️ Deteniendo sistema ML...")
        ml_backend.terminate()
        print("   ✓ Sistema ML detenido")
        print("\n👋 ¡Hasta luego!\n")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
