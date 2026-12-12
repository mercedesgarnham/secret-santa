import json
import random

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.title("🎅 Secret Santa")


def boton_copiar(texto: str):
    """Muestra un botón que copia `texto` al portapapeles."""
    texto_js = json.dumps(texto).replace("</", "<\\/")
    components.html(
        f"""
        <button id="copiar" style="
            padding: 0.4rem 0.9rem; border-radius: 0.5rem; cursor: pointer;
            border: 1px solid #ccc; background: white; font-size: 0.95rem;">
            📋 Copiar texto
        </button>
        <span id="ok" style="margin-left: 8px; font-family: sans-serif; color: green;"></span>
        <script>
        const texto = {texto_js};
        document.getElementById("copiar").onclick = async () => {{
            try {{
                await navigator.clipboard.writeText(texto);
            }} catch (e) {{
                // Alternativa para navegadores que bloquean el portapapeles en iframes
                const ta = document.createElement("textarea");
                ta.value = texto;
                document.body.appendChild(ta);
                ta.select();
                document.execCommand("copy");
                ta.remove();
            }}
            document.getElementById("ok").textContent = "¡Copiado!";
        }};
        </script>
        """,
        height=50,
    )


# Inicializar session_state
if "asignaciones" not in st.session_state:
    st.session_state.asignaciones = None

st.header("1. Cargar nombres")

nombres = st.text_input(
    "Ingresá los nombres separados por coma:",
    placeholder="Ej: Mer, Peter, Vicky, Alan"
)

lista = [n.strip() for n in nombres.split(",") if n.strip()]

# Mostrar la lista de nombres a medida que se cargan, para revisarla
if lista:
    st.markdown("**Participantes:**")
    st.markdown("\n".join(f"{i}. {n}" for i, n in enumerate(lista, start=1)))

if st.button("Generar asignaciones"):
    if len(lista) < 2:
        st.error("Necesitás al menos 2 personas.")
    elif len(set(lista)) != len(lista):
        st.error("Hay nombres repetidos. Revisá la lista.")
    else:
        asignados = lista.copy()
        random.shuffle(asignados)

        # Evitar asignación a sí mismo
        while any(a == b for a, b in zip(lista, asignados)):
            random.shuffle(asignados)

        df = pd.DataFrame({"persona": lista, "regala_a": asignados})
        st.session_state.asignaciones = df
        st.session_state.pop("mostrar", None)
        st.success("¡Asignaciones generadas y guardadas de forma oculta!")

# ---------------------------------------------------------------
st.header("2. Consulta tu asignación")

if st.session_state.asignaciones is None:
    st.info("Primero generá las asignaciones arriba.")
else:
    df = st.session_state.asignaciones

    # Elegir el nombre de una lista desplegable (evita errores de tipeo)
    nombre = st.selectbox(
        "Elegí tu nombre para ver a quién le regalás:",
        options=df["persona"].tolist(),
        index=None,
        placeholder="Seleccioná tu nombre",
    )

    if st.button("Ver asignación"):
        if nombre is None:
            st.error("Elegí un nombre de la lista.")
        else:
            destino = df.loc[df["persona"] == nombre, "regala_a"].iloc[0]
            # Guardar destino temporalmente para mostrarlo
            st.session_state.mostrar = {"persona": nombre, "destino": destino}

    # Mostrar solo si existe y corresponde al nombre elegido
    mostrar = st.session_state.get("mostrar")
    if mostrar and mostrar["persona"] == nombre:
        st.write(f"A {mostrar['persona']} le toca regalarle a: **{mostrar['destino']}**")
        boton_copiar(f"A {mostrar['persona']} le toca regalarle a: {mostrar['destino']}")

        # Botón para borrar la pantalla
        if st.button("Ocultar"):
            del st.session_state["mostrar"]
            st.rerun()