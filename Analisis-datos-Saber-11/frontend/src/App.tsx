
import { Navigate, useNavigate, useLocation } from "react-router-dom";
import { useEffect, useState } from "react";

// Páginas de la aplicación
import InicioSesion from "./pages/InicioSesion";
import CargarDatosPage from "./pages/CargarDatosPage";
import DashboardIntegralPage from "./pages/DashboardIntegralPage";
import VisualizarGraficasPage from "./pages/VisualizarGraficasPage";
import GestionUsuariosPage from "./pages/GestionUsuariosPage";

// Componentes compartidos
import EncabezadoInstitucional from "./components/EncabezadoInstitucional";
import MenuLateral from "./components/Menu";

// Hook para procesar archivos
import { useSubirArchivo } from "./hooks/useSubirArchivo";

// Tipos de navegación y usuario
import type { SeccionMenu } from "./types/navegacion";
import type { Usuario } from "./types/usuario";

// Páginas internas del módulo de resultados
type PaginaResultados = "cargar" | "graficas" | "dashboard";

// Sección inicial según el rol
function seccionInicial(usuario: Usuario): SeccionMenu {
  return usuario.rol === "administrador"
    ? "usuarios"
    : "resultados";
}

function App() {
  const navigate = useNavigate();
  const location = useLocation();

  // Usuario autenticado
  const [usuario, setUsuario] = useState<Usuario | null>(null);

  // Verificación de sesión
  const [verificandoSesion, setVerificandoSesion] = useState(true);

  // Sección seleccionada en el menú lateral
  const [seccionActiva, setSeccionActiva] =
    useState<SeccionMenu>("resultados");

  // Página interna del módulo de resultados
  const [paginaActual, setPaginaActual] =
    useState<PaginaResultados>("cargar");

  // Datos y funciones del procesamiento ETL
  const {
    resultado,
    cargando,
    error,
    subirArchivo,
  } = useSubirArchivo();

  // Verifica si existen resultados procesados correctamente
  const procesamientoExitoso =
    resultado !== null &&
    resultado.registros.length > 0 &&
    resultado.total_errores === 0 &&
    !cargando &&
    !error;

  // Restaura la sesión desde Django
  useEffect(() => {
    const restaurarSesion = async () => {
      try {
        const respuesta = await fetch(
          "http://localhost:8000/api/sesion/",
          { credentials: "include" }
        );

        if (!respuesta.ok) return;

        const datos = await respuesta.json();

        if (datos.autenticado && datos.usuario) {
          const usuarioSesion = datos.usuario as Usuario;

          setUsuario(usuarioSesion);
          setSeccionActiva(seccionInicial(usuarioSesion));
        }

      } catch {
        // Si Django no responde, se mantiene el login.
      } finally {
        setVerificandoSesion(false);
      }
    };

    restaurarSesion();
  }, []);

  // Guarda el usuario después de iniciar sesión
  const iniciarSesion = (usuarioAutenticado: Usuario) => {
    setUsuario(usuarioAutenticado);
    setSeccionActiva(seccionInicial(usuarioAutenticado));
    setPaginaActual("cargar");

    navigate(
      usuarioAutenticado.rol === "administrador"
        ? "/usuarios"
        : "/analisis",
      { replace: true }
    );
  };

  // Cambia la sección seleccionada en el menú
  const seleccionarSeccion = (seccion: SeccionMenu) => {

    // El dashboard no es una sección independiente
    if (seccion === "dashboard") return;

    setSeccionActiva(seccion);
    setPaginaActual("cargar");
  };

  // Abre una página de análisis si existen resultados válidos
  const abrirAnalisis = (pagina: "graficas" | "dashboard") => {
    if (usuario?.rol !== "funcionario") return;

    if (!procesamientoExitoso) return;

    setSeccionActiva("resultados");
    setPaginaActual(pagina);
  };

  // Regresa a la pantalla de carga
  const volverACargar = () => {
    setSeccionActiva("resultados");
    setPaginaActual("cargar");
  };

  // Cierra la sesión en Django
  const cerrarSesion = async () => {
    try {
      await fetch("http://localhost:8000/api/cerrar/", {
        method: "POST",
        credentials: "include",
      });

    } catch {
      // Se limpia el estado local aunque falle la petición.
    } finally {
      setUsuario(null);
      setSeccionActiva("resultados");
      setPaginaActual("cargar");

      navigate("/iniciar-sesion", { replace: true });

      // Reinicia la aplicación y elimina los resultados temporales
      window.location.reload();
    }
  };

  // Pantalla de verificación de sesión
  if (verificandoSesion) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#F4F6F9]">
        <p className="text-gray-500">
          Comprobando sesión...
        </p>
      </div>
    );
  }

  // Ruta inicial según el rol
  const rutaInicial =
    usuario?.rol === "administrador"
      ? "/usuarios"
      : "/analisis";

  // Control de acceso según la ruta y el rol
  const accesoPermitido =
    location.pathname === "/analisis"
      ? usuario?.rol === "funcionario"
      : location.pathname === "/usuarios"
        ? usuario?.rol === "administrador"
        : false;

  if (location.pathname === "/") {
    return (
      <Navigate
        to={usuario ? rutaInicial : "/iniciar-sesion"}
        replace
      />
    );
  }

  if (location.pathname === "/iniciar-sesion") {
    return usuario
      ? <Navigate to={rutaInicial} replace />
      : <InicioSesion onLoginExitoso={iniciarSesion} />;
  }

  if (!usuario) {
    return <Navigate to="/iniciar-sesion" replace />;
  }

  if (!accesoPermitido) {
    return <Navigate to={rutaInicial} replace />;
  }

  // Estructura principal de la plataforma
  return (
    <div className="min-h-screen bg-[#F4F6F9]">

      <EncabezadoInstitucional />

      <div className="flex min-h-screen flex-col lg:flex-row">

        {/* Menú lateral */}
        <MenuLateral
          seccionActiva={seccionActiva}
          rol={usuario.rol}
          onSeleccionar={seleccionarSeccion}
          onCerrarSesion={cerrarSesion}
        />

        <main className="min-w-0 flex-1">

          {/* Módulo de resultados Saber 11 */}
          {seccionActiva === "resultados" &&
            usuario.rol === "funcionario" && (

              paginaActual === "dashboard" &&
              procesamientoExitoso &&
              resultado ? (

                <DashboardIntegralPage
                  registros={resultado.registros}
                  onVolver={volverACargar}
                  onIrACargar={volverACargar}
                />

              ) : paginaActual === "graficas" &&
                procesamientoExitoso &&
                resultado ? (

                <VisualizarGraficasPage
                  registros={resultado.registros}
                  onVolver={volverACargar}
                />

              ) : (

                <CargarDatosPage
                  resultado={resultado}
                  cargando={cargando}
                  error={error}
                  subirArchivo={subirArchivo}
                  onVerGraficas={() => abrirAnalisis("graficas")}
                  onAbrirDashboard={() => abrirAnalisis("dashboard")}
                />

              )
          )}

          {/* Simulacros: únicamente funcionario */}
          {seccionActiva === "simulacros" &&
            usuario.rol === "funcionario" && (

              <section className="m-6 rounded-2xl border border-gray-200 bg-white p-8 shadow-sm">

                <h1 className="text-2xl font-bold text-[#102A5E]">
                  Simulacros
                </h1>

                <p className="mt-3 text-gray-500">
                  Aquí se integrará el módulo de simulacros Saber 11.
                </p>

              </section>
          )}

          {/* Gestión de usuarios: únicamente administrador */}
          {seccionActiva === "usuarios" &&
            usuario.rol === "administrador" && (

              <GestionUsuariosPage usuarioActual={usuario} />

          )}

          {/* Perfil del usuario */}
          {seccionActiva === "perfil" && (

            <section className="m-6 rounded-2xl border border-gray-200 bg-white p-8 shadow-sm">

              <h1 className="text-2xl font-bold text-[#102A5E]">
                Mi perfil
              </h1>

              <p className="mt-3 text-gray-500">
                {usuario.nombre} {usuario.apellido}
              </p>

              <p className="mt-1 text-sm text-gray-500">
                Rol: {usuario.rol}
              </p>

              <p className="mt-1 text-sm text-gray-500">
                Correo: {usuario.correo}
              </p>

            </section>
          )}

        </main>
      </div>
    </div>
  );
}

export default App;
