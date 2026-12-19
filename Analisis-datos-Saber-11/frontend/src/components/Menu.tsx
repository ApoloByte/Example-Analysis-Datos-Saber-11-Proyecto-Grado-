
import type { SeccionMenu } from "../types/navegacion";
import type { Rol } from "../types/usuario";

// Propiedades que recibe el componente
interface MenuProps {
  seccionActiva: SeccionMenu;
  rol: Rol;
  onSeleccionar: (seccion: SeccionMenu) => void;
  onCerrarSesion: () => void;
}

export default function Menu({
  seccionActiva,
  rol,
  onSeleccionar,
  onCerrarSesion,
}: MenuProps) {

  // Opciones del menú y roles autorizados
  const opciones: {
    id: SeccionMenu;
    nombre: string;
    roles: Rol[];
  }[] = [
    {
      id: "resultados",
      nombre: "Resultados Saber 11",
      roles: ["funcionario"],
    },
    {
      id: "simulacros",
      nombre: "Simulacros",
      roles: ["funcionario"],
    },
    {
      id: "usuarios",
      nombre: "Gestionar usuarios",
      roles: ["administrador"],
    },
    {
      id: "perfil",
      nombre: "Mi perfil",
      roles: ["funcionario", "administrador"],
    },
  ];

  // Muestra únicamente las opciones permitidas para el rol
  const opcionesVisibles = opciones.filter((opcion) =>
    opcion.roles.includes(rol)
  );

  // El dashboard pertenece al módulo de resultados Saber 11
  const seccionMenu =
    seccionActiva === "dashboard"
      ? "resultados"
      : seccionActiva;

  return (
    <aside
      className="
        w-full
        border-b border-[#E1E8F0]
        bg-white
        p-5
        lg:sticky
        lg:top-0
        lg:h-screen
        lg:w-64
        lg:shrink-0
        lg:border-b-0
        lg:border-r
        lg:overflow-y-auto
      "
    >
      {/* Título del menú */}
      <h2 className="mb-5 text-xs font-bold uppercase tracking-wider text-[#94A3B8]">
        Menú principal
      </h2>

      {/* Opciones de navegación */}
      <nav
        aria-label="Navegación principal"
        className="space-y-2"
      >
        {opcionesVisibles.map((opcion) => (
          <button
            key={opcion.id}
            type="button"
            onClick={() => onSeleccionar(opcion.id)}
            aria-current={
              seccionMenu === opcion.id
                ? "page"
                : undefined
            }
            className={`
              w-full
              rounded-xl
              px-4
              py-3
              text-left
              text-sm
              font-medium
              transition-colors

              ${
                seccionMenu === opcion.id
                  ? "bg-[#EAF1FF] text-[#3366CC]"
                  : "text-[#667085] hover:bg-[#F4F6F9]"
              }
            `}
          >
            {opcion.nombre}
          </button>
        ))}
      </nav>

      {/* Cerrar sesión */}
      <div className="mt-8 border-t border-[#E1E8F0] pt-5">
        <button
          type="button"
          onClick={onCerrarSesion}
          className="
            w-full
            rounded-xl
            px-4
            py-3
            text-left
            text-sm
            font-medium
            text-red-600
            transition-colors
            hover:bg-red-50
          "
        >
          Cerrar sesión
        </button>
      </div>
    </aside>
  );
}
