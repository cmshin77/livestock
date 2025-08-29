#######################
# Import libraries
import streamlit as st
import pandas as pd
import altair as alt
import plotly.express as px

#######################
# Page configuration
st.set_page_config(
    page_title="US Population Dashboard",
    page_icon="🏂",
    layout="wide",
    initial_sidebar_state="expanded")

alt.themes.enable("default")

#######################
# CSS styling
st.markdown("""
<style>

[data-testid="block-container"] {
    padding-left: 2rem;
    padding-right: 2rem;
    padding-top: 1rem;
    padding-bottom: 0rem;
    margin-bottom: -7rem;
}

[data-testid="stVerticalBlock"] {
    padding-left: 0rem;
    padding-right: 0rem;
}

[data-testid="stMetric"] {
    background-color: #f5f5f5;   /* 밝은 회색 → 흰색 느낌 */
    color: #000000;              /* 글자 검정색 */
    text-align: center;
    padding: 15px 0;
    border-radius: 10px;         /* 둥근 모서리 (선택) */
    border: 1px solid #ddd;      /* 옅은 테두리 (선택) */
}

[data-testid="stMetricLabel"] {
  display: flex;
  justify-content: center;
  align-items: center;
}

[data-testid="stMetricDeltaIcon-Up"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

[data-testid="stMetricDeltaIcon-Down"] {
    position: relative;
    left: 38%;
    -webkit-transform: translateX(-50%);
    -ms-transform: translateX(-50%);
    transform: translateX(-50%);
}

</style>
""", unsafe_allow_html=True)


#######################
# Load data
df_reshaped = pd.read_excel('livestocks.xlsx') ## 분석 데이터 넣기


#######################
# Sidebar
with st.sidebar:
    # ===== 사이드바: 필터 & 설정 =====
    st.title("축산 데이터 대시보드")
    st.caption("원하는 조건을 선택해 데이터를 탐색하세요.")

    # 색상 테마 (Plotly choropleth/막대그래프 등에 사용)
    color_theme = st.selectbox(
        "색상 테마",
        ["blues", "greens", "reds", "purples", "viridis", "cividis", "plasma", "magma"],
        index=0
    )

    # 집계 단위
    agg_level = st.radio("집계 단위", ["시도", "시군구", "읍면동"], horizontal=True, index=0)

    # ----------------
    # 필터 옵션 생성
    # ----------------
    # 결측 제거 후 정렬
    species_all = sorted(df_reshaped["축종"].dropna().unique().tolist())
    sido_all = sorted(df_reshaped["시도"].dropna().unique().tolist())

    # 1) 축종 필터
    selected_species = st.multiselect("축종 선택", options=species_all, default=species_all)

    # 2) 시도 필터
    selected_sido = st.multiselect("시도 선택", options=sido_all, default=sido_all)

    # 시군구/읍면동 옵션은 상위 선택에 따라 동적 생성
    _tmp = df_reshaped[df_reshaped["시도"].isin(selected_sido)] if selected_sido else df_reshaped
    sigungu_all = sorted(_tmp["시군구"].dropna().unique().tolist())
    selected_sigungu = st.multiselect("시군구 선택", options=sigungu_all, default=sigungu_all)

    _tmp2 = _tmp[_tmp["시군구"].isin(selected_sigungu)] if selected_sigungu else _tmp
    eupmyeon_all = sorted(_tmp2["읍면동"].dropna().unique().tolist())
    selected_eupmyeon = st.multiselect("읍면동 선택 (선택 사항)", options=eupmyeon_all)

    # 3) 지표 선택
    metric_options = [
        "사육두수(두)", "농가수(호)", "가축분뇨발생량(톤/일)",
        "자가처리_정화방류(톤/일)", "자가처리_퇴비화(톤/일)", "자가처리_액비화(톤/일)",
        "미처리(톤/일)",
        "위탁처리_공공처리시설(톤/일)", "위탁처리_공동처리시설(톤/일)",
        "위탁처리_재활용신고자(톤/일)", "위탁처리_가축분뇨처리업(톤/일)"
    ]
    selected_metric = st.selectbox("지표 선택", metric_options, index=0)

    # ----------------
    # 필터 적용
    # ----------------
    filtered = df_reshaped.copy()
    if selected_species:
        filtered = filtered[filtered["축종"].isin(selected_species)]
    if selected_sido:
        filtered = filtered[filtered["시도"].isin(selected_sido)]
    if selected_sigungu:
        filtered = filtered[filtered["시군구"].isin(selected_sigungu)]
    if selected_eupmyeon:
        filtered = filtered[filtered["읍면동"].isin(selected_eupmyeon)]

    # 집계 테이블 (메인 패널/플롯에서 활용)
    group_cols_map = {
        "시도": ["시도"],
        "시군구": ["시도", "시군구"],
        "읍면동": ["시도", "시군구", "읍면동"],
    }
    group_cols = group_cols_map[agg_level]

    grouped = filtered.groupby(group_cols, dropna=False, as_index=False).agg({
        "사육두수(두)": "sum",
        "농가수(호)": "sum",
        "가축분뇨발생량(톤/일)": "sum",
        "자가처리_정화방류(톤/일)": "sum",
        "자가처리_퇴비화(톤/일)": "sum",
        "자가처리_액비화(톤/일)": "sum",
        "미처리(톤/일)": "sum",
        "위탁처리_공공처리시설(톤/일)": "sum",
        "위탁처리_공동처리시설(톤/일)": "sum",
        "위탁처리_재활용신고자(톤/일)": "sum",
        "위탁처리_가축분뇨처리업(톤/일)": "sum",
    })

    # 세션 상태에 저장(아래 메인 패널/그래프에서 재사용)
    st.session_state["color_theme"] = color_theme
    st.session_state["agg_level"] = agg_level
    st.session_state["selected_metric"] = selected_metric
    st.session_state["filtered_df"] = filtered
    st.session_state["grouped_df"] = grouped

    # 초기화 버튼
    if st.button("필터 초기화"):
        st.session_state.clear()
        st.experimental_rerun()


#######################
# Plots



#######################
# Dashboard Main Panel
col = st.columns((1.5, 4.5, 2), gap='medium')

# with col[0]:
with col[0]:
    st.markdown("### 📌 요약 지표")

    grouped = st.session_state["grouped_df"]
    metric = st.session_state["selected_metric"]

    # 데이터 존재 여부 확인
    if not grouped.empty:
        total_val = grouped[metric].sum()
        avg_val = grouped[metric].mean()
        max_row = grouped.loc[grouped[metric].idxmax()]
        min_row = grouped.loc[grouped[metric].idxmin()]

        # 핵심 지표 카드
        st.metric(label=f"총 {metric}", value=f"{total_val:,.0f}")
        st.metric(label=f"평균 {metric}", value=f"{avg_val:,.1f}")

        st.metric(
            label=f"최대 {metric} 지역",
            value=f"{max_row[metric]:,.0f}",
            delta=f"{' > '.join([str(x) for x in max_row.values[:-1]])}"
        )

        st.metric(
            label=f"최소 {metric} 지역",
            value=f"{min_row[metric]:,.0f}",
            delta=f"{' > '.join([str(x) for x in min_row.values[:-1]])}"
        )

        # 처리 비율 시각화 (자가처리 vs 위탁처리 vs 미처리)
        st.markdown("---")
        st.markdown("#### 가축분뇨 처리 비율")

        process_cols = [
            "자가처리_정화방류(톤/일)", "자가처리_퇴비화(톤/일)", "자가처리_액비화(톤/일)",
            "위탁처리_공공처리시설(톤/일)", "위탁처리_공동처리시설(톤/일)",
            "위탁처리_재활용신고자(톤/일)", "위탁처리_가축분뇨처리업(톤/일)", "미처리(톤/일)"
        ]

        process_sum = grouped[process_cols].sum().reset_index()
        process_sum.columns = ["처리방식", "값"]

        fig_pie = px.pie(
            process_sum,
            names="처리방식",
            values="값",
            color_discrete_sequence=px.colors.sequential.Blues
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("선택한 조건에 해당하는 데이터가 없습니다.")


# with col[1]:
with col[1]:
    st.markdown("### 🗺️ 지도 & 히트맵")

    grouped = st.session_state["grouped_df"]
    filtered = st.session_state["filtered_df"]
    metric = st.session_state["selected_metric"]
    color_theme = st.session_state["color_theme"]
    agg_level = st.session_state["agg_level"]

    if grouped.empty:
        st.info("선택한 조건에 해당하는 데이터가 없습니다.")
    else:
        # ---------------------------
        # (1) 대한민국 버블 맵 (시도 중심 좌표 사용)
        # ---------------------------
        st.markdown("#### 지역 분포 (시도 기준 버블 맵)")

        # 시도 중심 좌표(대략값). 필요한 시도만 쓰이며, 누락 시 지도에서 제외됩니다.
        sido_coords = {
            "서울특별시": (37.5665, 126.9780),
            "부산광역시": (35.1796, 129.0756),
            "대구광역시": (35.8714, 128.6014),
            "인천광역시": (37.4563, 126.7052),
            "광주광역시": (35.1595, 126.8526),
            "대전광역시": (36.3504, 127.3845),
            "울산광역시": (35.5384, 129.3114),
            "세종특별자치시": (36.4800, 127.2890),
            "경기도": (37.4138, 127.5183),
            "강원특별자치도": (37.8228, 128.1555),
            "충청북도": (36.6357, 127.4917),
            "충청남도": (36.5184, 126.8000),
            "전라북도": (35.7175, 127.1530),
            "전라남도": (34.8679, 126.9910),
            "경상북도": (36.4919, 128.8889),
            "경상남도": (35.4606, 128.2132),
            "제주특별자치도": (33.4996, 126.5312),
        }

        # 시도 단위로 집계(지도는 시도 기준으로 통일)
        map_df = filtered.groupby("시도", as_index=False)[metric].sum()
        map_df["lat"] = map_df["시도"].map(lambda s: sido_coords.get(s, (None, None))[0])
        map_df["lon"] = map_df["시도"].map(lambda s: sido_coords.get(s, (None, None))[1])
        map_df = map_df.dropna(subset=["lat", "lon"])

        if map_df.empty:
            st.warning("지도를 표시할 시도 좌표가 없습니다. 필터를 조정해 주세요.")
        else:
            fig_geo = px.scatter_geo(
                map_df,
                lat="lat",
                lon="lon",
                size=metric,
                color=metric,
                hover_name="시도",
                size_max=40,
                color_continuous_scale=color_theme,
                projection="natural earth",
            )
            # 한반도 영역으로 시야 제한
            fig_geo.update_geos(
                scope="asia",
                showcountries=False,
                lataxis_range=[33.0, 39.6],
                lonaxis_range=[124.0, 132.5],
                showland=True,
            )
            fig_geo.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=430)
            st.plotly_chart(fig_geo, use_container_width=True)

        # ---------------------------
        # (2) 히트맵 (지역 × 축종)
        # ---------------------------
        st.markdown("#### 지역 × 축종 히트맵")

        # 히트맵의 지역 축은 사용자 집계 단위에 맞춰 설정
        # (최소 '시도'는 보장)
        area_col = {"시도": "시도", "시군구": "시군구", "읍면동": "읍면동"}[agg_level]
        if area_col not in filtered.columns:
            area_col = "시도"

        # 축종 × 지역 합계 피벗
        heat_df = (
            filtered.groupby([area_col, "축종"], as_index=False)[metric]
            .sum()
            .pivot(index="축종", columns=area_col, values=metric)
            .fillna(0)
        )

        # 컬럼 수가 너무 많으면 상위 지역 N개만 표시
        # (선택 지표 총합 기준 상위 12개 지역)
        totals = heat_df.sum(axis=0).sort_values(ascending=False)
        top_cols = totals.head(12).index.tolist()
        heat_df = heat_df[top_cols]

        if heat_df.empty:
            st.warning("히트맵을 구성할 데이터가 없습니다.")
        else:
            fig_heat = px.imshow(
                heat_df.values,
                labels=dict(x=area_col, y="축종", color=metric),
                x=heat_df.columns.tolist(),
                y=heat_df.index.tolist(),
                color_continuous_scale=color_theme,
                aspect="auto",
            )
            fig_heat.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=430)
            st.plotly_chart(fig_heat, use_container_width=True)

        # 보조 표(선택 지표 상위 지역 TOP 10)
        st.markdown("#### 상위 지역 TOP 10 (선택 지표 기준)")
        top_table = (
            grouped.sort_values(by=metric, ascending=False)
                   .head(10)
                   .reset_index(drop=True)
        )
        st.dataframe(top_table, use_container_width=True, height=300)



# with col[2]:
with col[2]:
    st.markdown("### 📊 상세 분석")

    grouped = st.session_state["grouped_df"]
    metric = st.session_state["selected_metric"]
    color_theme = st.session_state["color_theme"]

    if grouped.empty:
        st.info("선택한 조건에 해당하는 데이터가 없습니다.")
    else:
        # ---------------------------
        # (1) Top 지역 랭킹 (상위 5)
        # ---------------------------
        st.markdown("#### 🔝 Top 지역 랭킹")

        top_rank = grouped.sort_values(by=metric, ascending=False).head(5)
        fig_bar = px.bar(
            top_rank,
            x=metric,
            y=top_rank.iloc[:, 0],   # 첫 번째 컬럼(시도/시군구/읍면동)
            orientation="h",
            text=metric,
            color=metric,
            color_continuous_scale=color_theme,
        )
        fig_bar.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig_bar.update_layout(
            yaxis=dict(title="지역", categoryorder="total ascending"),
            xaxis_title=metric,
            margin=dict(l=0, r=0, t=0, b=0),
            height=300
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # ---------------------------
        # (2) 처리방식 막대그래프 (비율)
        # ---------------------------
        st.markdown("#### ♻️ 가축분뇨 처리 방식 분석")

        process_cols = [
            "자가처리_정화방류(톤/일)", "자가처리_퇴비화(톤/일)", "자가처리_액비화(톤/일)",
            "위탁처리_공공처리시설(톤/일)", "위탁처리_공동처리시설(톤/일)",
            "위탁처리_재활용신고자(톤/일)", "위탁처리_가축분뇨처리업(톤/일)", "미처리(톤/일)"
        ]
        proc_sum = grouped[process_cols].sum().reset_index()
        proc_sum.columns = ["처리방식", "값"]

        fig_proc = px.bar(
            proc_sum,
            x="처리방식",
            y="값",
            color="처리방식",
            text="값",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig_proc.update_traces(texttemplate="%{text:,.1f}", textposition="outside")
        fig_proc.update_layout(
            xaxis_title="",
            yaxis_title="톤/일",
            margin=dict(l=0, r=0, t=0, b=0),
            height=300
        )
        st.plotly_chart(fig_proc, use_container_width=True)

        # ---------------------------
        # (3) 데이터 출처 및 설명
        # ---------------------------
        with st.expander("ℹ️ 데이터 설명 / 출처"):
            st.markdown("""
            - **데이터 출처**: 환경부 / 지자체 축산 데이터  
            - **지표 설명**  
                - `사육두수(두)`: 해당 지역에서 사육되는 가축의 총 마릿수  
                - `농가수(호)`: 가축을 사육하는 농가의 수  
                - `가축분뇨발생량(톤/일)`: 하루 발생하는 가축 분뇨량  
                - `자가처리`: 농가 자체적으로 처리 (정화방류, 퇴비화, 액비화 등)  
                - `위탁처리`: 공공·공동 시설 또는 전문 업체를 통한 처리  
                - `미처리`: 처리되지 않은 분뇨량  
            - **활용 가능성**  
                - 지역별 축산 밀집 현황 파악  
                - 가축분뇨 처리 정책 수립 및 자원순환 전략에 활용  
            """)
