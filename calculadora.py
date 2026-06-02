import streamlit as st
import math
import matplotlib.pyplot as plt

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Software Hidráulico Premium - UTA Civil", layout="wide")

st.markdown(
    """
    <style>
        :root {
            --app-primary-text: #333333;
            --app-secondary-text: #555555;
            --app-accent-text: #800000;
        }

        @media (prefers-color-scheme: dark) {
            :root {
                --app-primary-text: #f4f4f5;
                --app-secondary-text: #d1d5db;
                --app-accent-text: #f59e0b;
            }
            .adaptive-bg {
                background-color: #0f172a !important;
            }
        }

        .adaptive-text {
            color: var(--app-primary-text) !important;
        }

        .adaptive-secondary {
            color: var(--app-secondary-text) !important;
        }

        .adaptive-accent {
            color: var(--app-accent-text) !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- ENCABEZADO INSTITUCIONAL (Intacto) ---
st.markdown("<h3 class='adaptive-accent' style='margin-bottom: 0;'>UNIVERSIDAD TÉCNICA DE AMBATO</h3>", unsafe_allow_html=True)
st.markdown("<b class='adaptive-text'>FACULTAD DE INGENIERÍA CIVIL Y MECÁNICA</b>", unsafe_allow_html=True)
st.markdown("<i class='adaptive-secondary'>Autor: Geovanna Garzón  |  Materia: Hidráulica</i>", unsafe_allow_html=True)
st.markdown("---")

# --- MENÚ Y DATOS DE ENTRADA ---
col_izq, col_der = st.columns([1, 1.5])

with col_izq:
    st.markdown("#### Parámetros de Entrada")
    tipo_seccion = st.selectbox("Seleccione el Tipo de Sección:", 
                                ["Rectangular", "Trapezoidal", "Triangular", "Compuesta (Ejercicio)"])

    # Lógica para activar/desactivar y poner valores por defecto según la sección
    def_b = 1.2 if tipo_seccion == "Compuesta (Ejercicio)" else 2.0
    def_z = 0.8 if tipo_seccion == "Compuesta (Ejercicio)" else 1.0
    def_D = 2.0

    dis_b = tipo_seccion == "Triangular"
    dis_z = tipo_seccion == "Rectangular"
    dis_D = tipo_seccion in ["Rectangular", "Trapezoidal", "Triangular"]

    b = st.number_input("Base / Ancho de solera (b) en metros:", value=def_b, disabled=dis_b, step=0.1)
    y = st.number_input("Tirante normal (y) en metros:", value=1.5, step=0.1)
    z = st.number_input("Talud (z):", value=def_z, disabled=dis_z, step=0.1)
    D = st.number_input("Diámetro (D) en metros:", value=def_D, disabled=dis_D, step=0.1)
    
    st.markdown("##### Variables Hidráulicas (Manning)")
    n_val = st.number_input("Coeficiente de rugosidad de Manning (n):", value=0.014, format="%.4f")
    s_val = st.number_input("Pendiente del canal (S) en m/m:", value=0.001, format="%.4f")

    # Botón de cálculo
    calcular_btn = st.button("⚙️ Calcular y Graficar Sección", type="primary", use_container_width=True)

with col_der:
    st.markdown("#### Visualización y Resultados")
    
    if calcular_btn:
        # Validaciones idénticas a tu código original
        if y <= 0:
            st.error("El tirante debe ser mayor a cero.")
        elif n_val <= 0:
            st.error("La rugosidad (n) debe ser mayor a cero.")
        elif s_val < 0:
            st.error("La pendiente (S) no puede ser negativa.")
        else:
            # Inicializamos la figura de Matplotlib tal como lo tenías
            fig, ax = plt.subplots(figsize=(6, 4))
            dibujar_triangulo_talud = False
            z_valor = 0.0
            error_msg = None

            # --- METODOLOGÍA Y CÁLCULOS (INTACTOS) ---
            if tipo_seccion == "Rectangular":
                area = b * y
                perimetro = b + 2 * y
                
                canal_x = [0, b, b, 0, 0]
                canal_y = [0, 0, y + 0.5, y + 0.5, 0]
                agua_x = [0, b, b, 0]
                agua_y = [0, 0, y, y]
                
                ax.plot([0, b], [y + 0.5, y + 0.5], color="#8B4513", linewidth=3.5)

            elif tipo_seccion == "Trapezoidal":
                z_valor = z
                dibujar_triangulo_talud = True
                area = y * (b + z * y)
                perimetro = b + 2 * y * math.sqrt(1 + z**2)
                
                y_max = y + 0.5
                canal_x = [-z*y_max, 0, b, b + z*y_max]
                canal_y = [y_max, 0, 0, y_max]
                agua_x = [-z*y, 0, b, b + z*y]
                agua_y = [y, 0, 0, y]
                
                ax.plot([-z*y_max, b + z*y_max], [y_max, y_max], color="#8B4513", linewidth=3.5)

            elif tipo_seccion == "Triangular":
                z_valor = z
                dibujar_triangulo_talud = True
                area = z * (y ** 2)
                perimetro = 2 * y * math.sqrt(1 + z ** 2)
                
                y_max = y + 0.5
                canal_x = [-z * y_max, 0, z * y_max]
                canal_y = [y_max, 0, y_max]
                agua_x = [-z * y, 0, z * y]
                agua_y = [y, 0, y]
                
                ax.plot([-z * y_max, z * y_max], [y_max, y_max], color="#8B4513", linewidth=3.5)

            elif tipo_seccion == "Compuesta (Ejercicio)":
                z_valor = z
                dibujar_triangulo_talud = True
                R = D / 2

                if y > D:
                    error_msg = "El tirante supera el diámetro del canal compuesto."
                else:
                    # Cálculos geométricos parciales
                    A1 = b * y
                    P1 = b 
                    A2 = 0.5 * z * (y ** 2)
                    P2 = y * math.sqrt(1 + z ** 2)

                    val_acos = (R - y) / R
                    val_acos = max(-1.0, min(1.0, val_acos))
                    theta = 2 * math.acos(val_acos)
                    
                    A3 = 0.5 * (0.5 * R**2 * (theta - math.sin(theta))) 
                    P3 = 0.5 * (R * theta) 

                    area = A1 + A2 + A3
                    perimetro = P1 + P2 + P3

                    canal_x = [-z * D, 0, b]
                    canal_y = [D, 0, 0]
                    
                    pasos = 40
                    for i in range(pasos + 1):
                        alpha = -math.pi/2 + (math.pi * i / pasos)
                        cx = b + R * math.cos(alpha)
                        cy = R + R * math.sin(alpha)
                        canal_x.append(cx)
                        canal_y.append(cy)

                    agua_x = [-z * y, 0, b]
                    agua_y = [y, 0, 0]
                    
                    val_asin = (y - R) / R
                    val_asin = max(-1.0, min(1.0, val_asin))
                    alpha_agua_max = math.asin(val_asin)
                        
                    for i in range(pasos + 1):
                        alpha = -math.pi/2 + ((alpha_agua_max - (-math.pi/2)) * i / pasos)
                        cx = b + R * math.cos(alpha)
                        cy = R + R * math.sin(alpha)
                        agua_x.append(cx)
                        agua_y.append(cy)

                    ax.plot([-z * D, b], [D, D], color="#8B4513", linewidth=3.5)

            if error_msg:
                st.warning(error_msg)
            else:
                # --- CÁLCULOS FINALES DE MANNING ---
                radio = area / perimetro if perimetro != 0 else 0
                if s_val > 0:
                    velocidad = (1.0 / n_val) * (radio ** (2.0 / 3.0)) * math.sqrt(s_val)
                    caudal = area * velocidad
                else:
                    velocidad = 0.0
                    caudal = 0.0

                # --- RENDERIZADO DEL GRÁFICO ---
                ax.plot(canal_x, canal_y, color="#8B4513", linewidth=3.5, label="Estructura del Canal")
                ax.fill(agua_x, agua_y, color="#1E90FF", alpha=0.5, label=f"Nivel de Agua (y = {y} m)")
                
                if dibujar_triangulo_talud:
                    y_tri1, y_tri2 = 0.8, 0.4
                    x_tri1 = -z_valor * y_tri1
                    x_tri2 = -z_valor * y_tri2
                    
                    t_x = [x_tri1, x_tri1, x_tri2, x_tri1]
                    t_y = [y_tri1, y_tri2, y_tri2, y_tri1]
                    
                    ax.plot(t_x, t_y, color="#D97706", linewidth=2.0)
                    ax.text(x_tri1 - 0.1, (y_tri1 + y_tri2)/2, "1", color="#D97706", fontsize=10, fontweight="bold", ha="right", va="center")
                    ax.text((x_tri1 + x_tri2)/2, y_tri2 - 0.12, f"{z_valor}", color="#D97706", fontsize=10, fontweight="bold", ha="center", va="top")

                ax.set_title(f"Perfil de Canal: {tipo_seccion}", fontsize=11, fontweight="bold")
                ax.set_xlabel("Ancho total (m)")
                ax.set_ylabel("Altura / Tirante (m)")
                ax.set_aspect('equal')
                ax.grid(True, linestyle=":", alpha=0.5)
                ax.legend(loc="upper left")
                
                st.pyplot(fig) # Muestra el gráfico en Streamlit

                # --- PANEL DE RESULTADOS ---
                st.success("Cálculo completado exitosamente.")
                st.info(
                    f"**RESULTADOS: {tipo_seccion.upper()}**\n\n"
                    f"📐 **Área Mojada (A):** {area:.3f} m²\n\n"
                    f"🔹 **Perímetro Mojado (P):** {perimetro:.3f} m\n\n"
                    f"🌊 **Radio Hidráulico (R):** {radio:.3f} m\n\n"
                    f"⚡ **Velocidad Flujo (V):** {velocidad:.3f} m/s\n\n"
                    f"💧 **Caudal Transportado (Q):** {caudal:.3f} m³/s"
                )
    else:
        st.info("👈 Ingrese los datos a la izquierda y presione 'Calcular' para ver la sección.")