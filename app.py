import streamlit as st
import numpy as np
import plotly.graph_objects as go
from math import radians, cos, sin, sqrt, asin

# =============================================================================
# CONFIGURACIÓN GENERAL
# =============================================================================
st.set_page_config(
    page_title="Geodesia en la Esfera",
    layout="wide"
)

st.title("🌍 Medición de Longitudes en la Esfera y en el Mapa")

st.markdown(r"""
Tensor métrico de la esfera:

$$
ds^2 = R^2 d\theta^2 + R^2 \sin^2\theta\, d\phi^2
$$
""")

# =============================================================================
# FUNCIONES GEOMÉTRICAS
# =============================================================================
def geo_a_cartesiano(lat, lon, R):

    lat_r = np.radians(lat)
    lon_r = np.radians(lon)

    x = R * np.cos(lat_r) * np.cos(lon_r)
    y = R * np.cos(lat_r) * np.sin(lon_r)
    z = R * np.sin(lat_r)

    return x, y, z


def distancia_extrinseca(lat1, lon1, lat2, lon2, R):

    x1, y1, z1 = geo_a_cartesiano(lat1, lon1, R)
    x2, y2, z2 = geo_a_cartesiano(lat2, lon2, R)

    return sqrt(
        (x1 - x2)**2 +
        (y1 - y2)**2 +
        (z1 - z2)**2
    )


def distancia_intrinseca(lat1, lon1, lat2, lon2, R):

    lat1_r, lon1_r, lat2_r, lon2_r = map(
        radians,
        [lat1, lon1, lat2, lon2]
    )

    dlon = lon2_r - lon1_r
    dlat = lat2_r - lat1_r

    a = (
        sin(dlat / 2)**2 +
        cos(lat1_r) *
        cos(lat2_r) *
        sin(dlon / 2)**2
    )

    return R * 2 * asin(sqrt(a))


# =============================================================================
# ESFERA 3D
# =============================================================================
@st.cache_resource
def crear_esfera(radio=6371):

    phi = np.linspace(0, 2*np.pi, 70)
    theta = np.linspace(0, np.pi, 45)

    phi_grid, theta_grid = np.meshgrid(phi, theta)

    x = radio * np.sin(theta_grid) * np.cos(phi_grid)
    y = radio * np.sin(theta_grid) * np.sin(phi_grid)
    z = radio * np.cos(theta_grid)

    fig = go.Figure()

    fig.add_trace(go.Surface(
        x=x,
        y=y,
        z=z,

        colorscale=[
            [0, 'rgb(20,60,150)'],
            [0.5, 'rgb(40,120,220)'],
            [1, 'rgb(90,180,255)']
        ],

        opacity=0.5,
        showscale=False,
        hoverinfo='none'
    ))

    # Paralelos
    for lat in [-60, -30, 0, 30, 60]:

        theta_c = np.radians(90 - lat)

        r_par = radio * np.sin(theta_c)
        z_par = radio * np.cos(theta_c)

        phi_vals = np.linspace(0, 2*np.pi, 80)

        fig.add_trace(go.Scatter3d(
            x=r_par * np.cos(phi_vals),
            y=r_par * np.sin(phi_vals),
            z=np.full_like(phi_vals, z_par),

            mode='lines',

            line=dict(
                color='rgba(255,255,255,0.35)',
                width=1
            ),

            hoverinfo='none',
            showlegend=False
        ))

    # Meridianos
    for lon in range(0, 360, 30):

        phi_rad = np.radians(lon)
        theta_vals = np.linspace(0, np.pi, 80)

        fig.add_trace(go.Scatter3d(
            x=radio * np.cos(phi_rad) * np.sin(theta_vals),
            y=radio * np.sin(phi_rad) * np.sin(theta_vals),
            z=radio * np.cos(theta_vals),

            mode='lines',

            line=dict(
                color='rgba(255,255,255,0.25)',
                width=1
            ),

            hoverinfo='none',
            showlegend=False
        ))

    fig.update_layout(

        scene=dict(
            aspectmode='cube',

            bgcolor='black',

            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.2)
            ),

            xaxis_visible=False,
            yaxis_visible=False,
            zaxis_visible=False
        ),

        width=400,
        height=400,

        margin=dict(
            l=0,
            r=0,
            b=0,
            t=0
        ),

        paper_bgcolor='black',
        plot_bgcolor='black'
    )

    return fig


# =============================================================================
# TRAYECTORIA EN LA ESFERA
# =============================================================================
def agregar_trayectoria_esfera(puntos, color):

    fig = go.Figure(
        data=st.session_state.figura_tierra.data,
        layout=st.session_state.figura_tierra.layout
    )

    xs = [p[0] for p in puntos]
    ys = [p[1] for p in puntos]
    zs = [p[2] for p in puntos]

    # Trayectoria
    fig.add_trace(go.Scatter3d(
        x=xs,
        y=ys,
        z=zs,

        mode='lines',

        line=dict(
            color=color,
            width=5
        ),

        hoverinfo='none'
    ))

    # Inicio / fin
    fig.add_trace(go.Scatter3d(
        x=[xs[0], xs[-1]],
        y=[ys[0], ys[-1]],
        z=[zs[0], zs[-1]],

        mode='markers',

        marker=dict(
            size=8,
            color=color,
            symbol='diamond'
        ),

        hoverinfo='none'
    ))

    return fig


# =============================================================================
# MAPA 2D
# =============================================================================
def mostrar_mapa(puntos, titulo):

    lats = [p[0] for p in puntos]
    lons = [p[1] for p in puntos]

    fig = go.Figure()

    # Trayectoria
    fig.add_trace(go.Scattergeo(
        lon=lons,
        lat=lats,

        mode='lines+markers',

        line=dict(
            width=4,
            color='red'
        ),

        marker=dict(
            size=8,
            color='red'
        ),

        name='Trayectoria'
    ))

    # Inicio / fin
    fig.add_trace(go.Scattergeo(
        lon=[lons[0], lons[-1]],
        lat=[lats[0], lats[-1]],

        mode='markers',

        marker=dict(
            size=14,
            color='gold',
            symbol='star'
        ),

        name='Inicio / Fin'
    ))

    fig.update_layout(

        title=dict(
            text=f"🗺️ {titulo}",
            x=0.5
        ),

        hovermode=False,

        geo=dict(

            projection_type='natural earth',

            showland=True,
            landcolor='rgb(235,235,235)',

            showocean=True,
            oceancolor='rgb(180,210,240)',

            showcountries=True,
            countrycolor='rgb(50,50,50)',
            countrywidth=1,

            showsubunits=True,
            subunitcolor='rgb(120,120,120)',
            subunitwidth=0.5,

            showcoastlines=True,
            coastlinecolor='rgb(60,60,60)',
            coastlinewidth=1,

            showlakes=True,
            lakecolor='rgb(180,210,240)',

            showframe=False,
            bgcolor='white'
        ),

        width=900,
        height=550,

        margin=dict(
            l=10,
            r=10,
            t=50,
            b=10
        )
    )

    return fig


# =============================================================================
# SIDEBAR
# =============================================================================
st.sidebar.header("⚙️ Parámetros")

R = st.sidebar.number_input(
    "Radio terrestre (km)",
    value=6371.0
)

modo = st.sidebar.radio(
    "Modo:",
    [
        "Ecuador",
        "Paralelo",
        "Ruta"
    ]
)

# =============================================================================
# INICIALIZAR ESFERA
# =============================================================================
if 'figura_tierra' not in st.session_state:

    st.session_state.figura_tierra = crear_esfera(R)

# =============================================================================
# ECUADOR
# =============================================================================
if modo == "Ecuador":

    puntos_geo = [
        (0, lon)
        for lon in range(-180, 181, 10)
    ]

    titulo = "Ecuador"

# =============================================================================
# PARALELO
# =============================================================================
elif modo == "Paralelo":

    latitud = st.sidebar.slider(
        "Latitud",
        -90,
        90,
        45
    )

    puntos_geo = [
        (latitud, lon)
        for lon in range(-180, 181, 10)
    ]

    titulo = f"Paralelo {latitud}°"

# =============================================================================
# RUTA
# =============================================================================
else:

    tipo_ruta = st.sidebar.radio(
        "Tipo de ruta:",
        [
            "Predefinida",
            "Manual"
        ]
    )

    # -------------------------------------------------------------------------
    # RUTAS PREDEFINIDAS
    # -------------------------------------------------------------------------
    if tipo_ruta == "Predefinida":

        rutas = {

            "🗽 Nueva York → Los Ángeles": [
                (40.7128, -74.0060),
                (34.0522, -118.2437)
            ],

            "🇬🇧 Londres → Tokio": [
                (51.5074, -0.1278),
                (35.6762, 139.6503)
            ],

            "🇧🇷 Río → Sydney": [
                (-22.9068, -43.1729),
                (-33.8688, 151.2093)
            ],

            "🏔️ Polo Norte → Polo Sur": [
                (90, 0),
                (-90, 0)
            ]
        }

        ruta = st.sidebar.selectbox(
            "Ruta:",
            list(rutas.keys())
        )

        puntos_geo = rutas[ruta]
        titulo = ruta

    # -------------------------------------------------------------------------
    # RUTA MANUAL
    # -------------------------------------------------------------------------
    else:

        st.sidebar.markdown(
            "Ingresa coordenadas en formato:\n"
            "`latitud, longitud`"
        )

        texto = st.sidebar.text_area(
            "Coordenadas",
            value=(
                "40.7128, -74.0060\n"
                "34.0522, -118.2437"
            ),
            height=140
        )

        puntos_geo = []

        for linea in texto.strip().split("\n"):

            if "," in linea:

                try:

                    lat, lon = map(
                        float,
                        linea.split(",")
                    )

                    if -90 <= lat <= 90 and -180 <= lon <= 180:
                        puntos_geo.append((lat, lon))

                except:
                    pass

        if len(puntos_geo) < 2:

            st.error(
                "Debes ingresar al menos dos puntos válidos."
            )

            st.stop()

        titulo = "Ruta personalizada"

        with st.expander("📍 Coordenadas ingresadas"):

            for i, (lat, lon) in enumerate(puntos_geo):

                st.write(
                    f"{i+1}. "
                    f"Latitud: {lat:.4f}°, "
                    f"Longitud: {lon:.4f}°"
                )

# =============================================================================
# CÁLCULOS
# =============================================================================
dist_ext = 0
dist_int = 0

for i in range(len(puntos_geo) - 1):

    lat1, lon1 = puntos_geo[i]
    lat2, lon2 = puntos_geo[i + 1]

    dist_ext += distancia_extrinseca(
        lat1,
        lon1,
        lat2,
        lon2,
        R
    )

    dist_int += distancia_intrinseca(
        lat1,
        lon1,
        lat2,
        lon2,
        R
    )

# Coordenadas 3D
puntos_cart = [
    geo_a_cartesiano(lat, lon, R)
    for lat, lon in puntos_geo
]

# =============================================================================
# RESULTADOS
# =============================================================================
st.header("📏 Comparación de métricas")

col1, col2, col3 = st.columns(3)

col1.metric(
    "📐 Distancia extrínseca",
    f"{dist_ext:,.0f} km"
)

col2.metric(
    "🌍 Distancia intrínseca",
    f"{dist_int:,.0f} km"
)

col3.metric(
    "⚡ Diferencia",
    f"{dist_int - dist_ext:,.0f} km",
    delta=f"{(dist_int/dist_ext - 1)*100:.1f}%"
)

# =============================================================================
# VISUALIZACIONES
# =============================================================================
col_mapa, col_esfera = st.columns([2, 1])

with col_mapa:

    fig_mapa = mostrar_mapa(
        puntos_geo,
        titulo
    )

    st.plotly_chart(
        fig_mapa,
        use_container_width=True
    )

with col_esfera:

    st.subheader("🌐 Esfera 3D")

    fig_3d = agregar_trayectoria_esfera(
        puntos_cart,
        '#44ff44'
    )

    st.plotly_chart(
        fig_3d,
        use_container_width=True
    )

# =============================================================================
# FUNDAMENTOS
# =============================================================================
with st.expander("📖 Fundamentos matemáticos"):

    st.markdown(r"""
### Tensor métrico

$$
g_{ij} =
\begin{pmatrix}
R^2 & 0 \\
0 & R^2\sin^2\theta
\end{pmatrix}
$$

### Elemento de línea

$$
ds^2 =
R^2 d\theta^2 +
R^2 \sin^2\theta \, d\phi^2
$$

### Longitud geodésica

$$
L =
\int
\sqrt{
g_{ij}\dot{x}^i\dot{x}^j
}\,dt
$$
""")