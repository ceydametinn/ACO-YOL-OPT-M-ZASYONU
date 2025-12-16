import os
from typing import List, Optional

import pandas as pd
import streamlit as st
import pydeck as pdk

from aco import run_aco
from utils import (
    Location,
    google_distance_matrix,
    haversine_matrix,
    load_locations,
)


@st.cache_data(show_spinner=False)
def get_locations(csv_path: str) -> List[Location]:
    return load_locations(csv_path)


def compute_distances(locations: List[Location], api_key: Optional[str] = None) -> List[List[float]]:
    if api_key:
        try:
            return google_distance_matrix(locations, api_key=api_key)
        except Exception as e:
            st.warning(f"Google Distance Matrix başarısız, haversine'e düşüldü. Hata: {e}")
    return haversine_matrix(locations)


def format_route(order: List[int], locations: List[Location]) -> List[str]:
    names = [locations[i].name for i in order]
    names.append(names[0])
    return names


def main() -> None:
    st.set_page_config(page_title="ACO ile Rota Optimizasyonu", layout="wide")
    st.title("Karınca Kolonisi Algoritması ile Yol Optimizasyonu")
    st.caption("Senaryo5: Ankara'daki 10 göletten su numunesi toplama (Streamlit + Google Maps API)")

    default_csv = os.path.join("data", "gps_goleler.csv")
    csv_path = st.text_input("Konum CSV yolu (name,lat,lon)", value=default_csv)
    try:
        locations = get_locations(csv_path)
    except Exception as e:
        st.error(f"Konumlar okunamadı: {e}")
        st.stop()

    col_api, col_seed = st.columns(2)
    with col_api:
        # API key'i öncelikle secrets, sonra ortam değişkeninden oku
        secret_key = None
        try:
            # doğrudan anahtar
            if "GOOGLE_API_KEY" in st.secrets:  # type: ignore[attr-defined]
                secret_key = st.secrets["GOOGLE_API_KEY"]  # type: ignore[index]
            # [general] bölümü altında olabilir
            elif "general" in st.secrets and "GOOGLE_API_KEY" in st.secrets["general"]:  # type: ignore[attr-defined]
                secret_key = st.secrets["general"]["GOOGLE_API_KEY"]  # type: ignore[index]
        except Exception:
            secret_key = None
        if not secret_key:
            secret_key = os.environ.get("GOOGLE_API_KEY")
        api_key = st.text_input("Google Maps API Key (opsiyonel)", value=secret_key or "", type="password")
        api_key = api_key.strip() or None
    with col_seed:
        seed = st.number_input("Rastgele tohum (opsiyonel)", value=42, step=1, format="%d")

    st.subheader("ACO Parametreleri")
    c1, c2, c3 = st.columns(3)
    with c1:
        ants = st.slider("Karınca sayısı", 5, 100, 30)
        iterations = st.slider("Iterasyon", 10, 500, 150)
    with c2:
        alpha = st.slider("Alpha (feromon etkisi)", 0.1, 5.0, 1.0, 0.1)
        beta = st.slider("Beta (sezgisel etkisi)", 0.1, 8.0, 5.0, 0.1)
    with c3:
        rho = st.slider("Buharlaşma oranı (rho)", 0.05, 0.95, 0.5, 0.05)
        q = st.slider("Q (feromon ekleme katsayısı)", 0.1, 5.0, 1.0, 0.1)

    if st.button("Optimizasyonu Başlat", type="primary"):
        with st.spinner("Mesafe matrisi hesaplanıyor..."):
            dist = compute_distances(locations, api_key)

        with st.spinner("Karınca Kolonisi çalışıyor..."):
            route, best_len, history = run_aco(
                dist=dist,
                alpha=alpha,
                beta=beta,
                rho=rho,
                num_ants=ants,
                iterations=iterations,
                q=q,
                seed=int(seed),
            )

        st.success(f"En kısa mesafe: {best_len:.2f} km")
        route_names = format_route(route, locations)
        st.write("Rota sırası:", " → ".join(route_names))

        # Mesafe grafiği
        hist_df = pd.DataFrame({"iterasyon": range(1, len(history) + 1), "en_iyi_mesafe": history})
        st.line_chart(hist_df, x="iterasyon", y="en_iyi_mesafe", height=300)

        # Harita: pydeck ile rota çizimi
        path_points = [{"lat": locations[i].lat, "lon": locations[i].lon, "name": locations[i].name} for i in route]
        # başlangıca dönüş
        path_points.append(path_points[0])

        st.subheader("Harita")
        # LineLayer için her kenarı (from->to) ayrı satır yap
        segments = []
        for i in range(len(route)):
            a = path_points[i]
            b = path_points[(i + 1) % len(route)]
            segments.append(
                {
                    "from_lon": a["lon"],
                    "from_lat": a["lat"],
                    "to_lon": b["lon"],
                    "to_lat": b["lat"],
                }
            )

        deck = pdk.Deck(
            initial_view_state=pdk.ViewState(
                latitude=sum(p["lat"] for p in path_points) / len(path_points),
                longitude=sum(p["lon"] for p in path_points) / len(path_points),
                zoom=8,
                pitch=0,
            ),
            layers=[
                pdk.Layer(
                    "ScatterplotLayer",
                    data=path_points,
                    get_position="[lon, lat]",
                    get_fill_color=[255, 0, 0],
                    get_radius=800,
                    pickable=True,
                ),
                pdk.Layer(
                    "LineLayer",
                    data=segments,
                    get_source_position="[from_lon, from_lat]",
                    get_target_position="[to_lon, to_lat]",
                    get_width=4,
                    get_color=[0, 120, 255],
                ),
            ],
            tooltip={"text": "{name}"},
        )
        st.pydeck_chart(deck)

        # İndirme
        csv_lines = ["sıra,ad,lat,lon"]
        for step, city_idx in enumerate(route):
            loc = locations[city_idx]
            csv_lines.append(f"{step+1},{loc.name},{loc.lat},{loc.lon}")
        first = locations[route[0]]
        csv_lines.append(f"{len(route)+1},{first.name},{first.lat},{first.lon}")
        st.download_button(
            "Rota CSV indir",
            data="\n".join(csv_lines),
            file_name="rota.csv",
            mime="text/csv",
        )

    with st.expander("Girdi verisi"):
        st.dataframe(pd.DataFrame([vars(l) for l in locations]))

    with st.expander("Nasıl çalışır?"):
        st.markdown(
            """
            - Distance Matrix: API key girerseniz Google driving distance; aksi halde kuş uçuşu (haversine).
            - ACO parametreleri: α (feromon), β (sezgisel), ρ (buharlaşma), karınca sayısı, iterasyon.
            - Sonuç: En kısa rota, mesafe grafiği, harita çizimi ve rota CSV indir.
            """
        )


if __name__ == "__main__":
    main()


