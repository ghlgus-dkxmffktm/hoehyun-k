import streamlit as st
import re

st.set_page_config(page_title="국어 서논술형 자동 채점 시스템", layout="wide")

st.title("📝 국어 서·논술형 모의 문항 자동 채점 시스템")
st.caption("2회고사 대비 [종일_서논술형] 모의 문항 활동지 기반 채점 엔진 (2026년 학업성취도 반영)")

# 세션 상태 초기화
if "set1_score" not in st.session_state:
    st.session_state.update({"set1_score": None, "set2_score": None, "set3_score": None})

# -------------------------------------------------------------------------
# 채점 유틸리티 함수
# -------------------------------------------------------------------------
def check_keywords(text, keywords, logic="and"):
    """키워드가 텍스트에 포함되어 있는지 논리에 따라 검사합니다."""
    if logic == "and":
        return all(k in text for k in keywords)
    return any(k in text for k in keywords)

# -------------------------------------------------------------------------
# 세트 1 채점 엔진 (사회적 촉진 / 사회적 억제)
# -------------------------------------------------------------------------
def evaluate_set1(ans1, ans2, ans3, text2_1, text2_2, text3_vis, text3_vis_eff, text3_aud, text3_aud_eff):
    results = {}
    
    # [서논술형 1]
    results["1-1"] = any(k in ans1 for k in ["쉬운 과제", "취미 생활", "좋아하는 과목"])
    results["1-2"] = any(k in ans2 for k in ["혼자 집중", "차분하게 혼자", "혼자 집중하는 시간"])
    results["1-3"] = "사회적 억제" in ans3.replace(" ", "")
    
    # [서논술형 2]
    # 정규식으로 문장 끝 괄호 내 명칭 추출
    m1 = re.search(r"\(([^)]+)\)\s*$", text2_1.strip())
    m2 = re.search(r"\(([^)]+)\)\s*$", text2_2.strip())
    
    if m1 and m2:
        method1, method2 = m1.group(1).strip(), m2.group(1).strip()
        
        # 중복 설명 방법 방지
        if method1 == method2:
            results["2-1"] = results["2-2"] = False
            results["2_msg"] = "오류: 서로 다른 2가지의 설명 방법을 사용해야 합니다."
        else:
            # (1)번 문장 검증 (예시 또는 촉진 상황)
            if "예시" in method1 or "비교" in method1:
                results["2-1"] = check_keywords(text2_1, ["쉬운", "커피숍", "도서관", "모임"], "or")
            else:
                results["2-1"] = False
                
            # (2)번 문장 검증 (대조 또는 억제 상황)
            if "대조" in method2:
                # 오개념 차단: 어려운 과제에 모임/도서관 등을 쓰면 오답
                if any(k in text2_2 for k in ["도서관", "커피숍", "모임"]):
                    results["2-2"] = False
                else:
                    results["2-2"] = check_keywords(text2_2, ["어렵거나", "도전", "혼자", "집중"], "or")
            else:
                results["2-2"] = False
            results["2_msg"] = "설명 방법 조건 만족"
    else:
        results["2-1"] = results["2-2"] = False
        results["2_msg"] = "오류: 각 문장 끝 괄호 안에 자신이 사용한 설명 방법 명칭을 표기해야 합니다."
        
    # [서논술형 3]
    # 시각 요소: 독립 공간 특성 파악
    results["3-vis"] = check_keywords(text3_vis, ["혼자", "독서실", "방", "책상", "클로즈업"], "or")
    # 시각 효과: 결론 방향 확인 (효율성, 집중)
    results["3-vis-eff"] = check_keywords(text3_vis_eff, ["효율", "집중", "부각", "전달"], "or")
    
    # 청각 요소: 고요함/정적 특성 파악
    results["3-aud"] = check_keywords(text3_aud, ["고요", "정적", "소음 없는", "배경음악 없는", "초침"], "or")
    # 청각 효과: 결론 방향 확인 (환경 조성, 공감)
    results["3-aud_eff"] = check_keywords(text3_aud_eff, ["환경", "조성", "공감", "몰입"], "or")
    
    return results

# -------------------------------------------------------------------------
# UI 레이아웃
# -------------------------------------------------------------------------
tabs = st.tabs(["[실전 1] 사회적 촉진/억제", "[실전 2] 정전기의 특징", "[실전 3] 인공지능과 예술"])

# -------------------------------------------------------------------------
# Tab 1: 실전 적용 - 1
# -------------------------------------------------------------------------
with tabs[0]:
    st.header("✏️ [실전 적용-1] 사회적 촉진과 사회적 억제")
    
    st.subheader("[서·논술형 1] 표 빈칸 채우기")
    col1, col2, col3 = st.columns(3)
    with col1:
        ans1 = st.text_input("(1) 과제의 특성 입력", placeholder="예: 비교적 쉬운 취미 생활")
    with col2:
        ans2 = st.text_input("(2) 효율적인 환경 및 방법 입력", placeholder="예: 차분하게 혼자 집중하는 시간을 가짐")
    with col3:
        ans3 = st.text_input("(3) 관련된 심리 현상 입력", placeholder="예: 사회적 억제")
        
    st.subheader("[서·논술형 2] 과제 난이도에 따른 효율적인 학습 전략 설명문")
    st.info("주어진 첫 문장: 과제의 특성과 난이도에 따라 우리의 학습 효율을 높이는 방법은 다르게 적용되어야 한다.")
    text2_1 = st.text_input("이어지는 문장 (1) 입력 (끝에 설명 방법 필수 명시)", placeholder="예: ~하는 것이 더 효율적일 수 있다. (예시)")
    text2_2 = st.text_input("이어지는 문장 (2) 입력 (끝에 설명 방법 필수 명시)", placeholder="예: ~차분하게 혼자 집중하는 시간을 가지는 것이 좋다. (대조)")
    
    st.subheader("[서·논술형 3] 상황에 맞는 학습 공간 선택법 영상 기획안")
    col_vis, col_aud = st.columns(2)
    with col_vis:
        st.markdown("**[장면 2] 시각 요소 (Ⓐ)**")
        text3_vis = st.text_area("시각 연출 계획 입력", placeholder="예: 혼자 독서실 책상에 앉아 공부하는 모습을 보여준다.", key="t3_v")
        text3_vis_eff = st.text_area("시각 요소의 효과 입력", placeholder="예: 혼자 집중해야 하는 환경의 특성을 시각화하여 메시지를 효과적으로 전달한다.", key="t3_ve")
    with col_aud:
        st.markdown("**[장면 2] 청각 요소 (Ⓑ)**")
        text3_aud = st.text_area("청각 연출 계획 입력", placeholder="예: 시계 초침 소리만 들리는 고요한 적막 상태를 연출한다.", key="t3_a")
        text3_aud_eff = st.text_area("청각 요소의 효과 입력", placeholder="예: 차분하게 혼자 집중할 수 있는 환경을 청각적으로 조성해 몰입감을 높인다.", key="t3_ae")
        
    if st.button("세트 1 답안 채점하기", type="primary"):
        res1 = evaluate_set1(ans1, ans2, ans3, text2_1, text2_2, text3_vis, text3_vis_eff, text3_aud, text3_aud_eff)
        
        st.subheader("📊 채점 결과 리포트")
        
        # 1번 채점 결과
        score_1 = sum([res1["1-1"], res1["1-2"], res1["1-3"]])
        st.markdown(f"**[서·논술형 1] 결과:** {score_1}/3점")
        st.write(f"- 빈칸 (1): {'✅ 통과' if res1['1-1'] else '❌ 오답 또는 키워드 누락'}")
        st.write(f"- 빈칸 (2): {'✅ 통과' if res1['1-2'] else '❌ 오답 또는 키워드 누락'}")
        st.write(f"- 빈칸 (3): {'✅ 통과' if res1['1-3'] else '❌ 오답 (정확한 용어 입력 필요)'}")
        
        # 2번 채점 결과
        st.markdown(f"**[서·논술형 2] 결과:** 메시지: `{res1['2_msg']}`")
        st.write(f"- 문장 (1): {'✅ 통과 (조건 부합)' if res1['2-1'] else '❌ 조건 미달 또는 설명 방법 매칭 오류'}")
        st.write(f"- 문장 (2): {'✅ 통과 (조건 부합)' if res1['2-2'] else '❌ 조건 미달 또는 오개념 감점(혼자 집중 맥락 필요)'}")
        
        # 3번 채점 결과
        score_3 = sum([res1["3-vis"], res1["3-vis-eff"], res1["3-aud"], res1["3-aud_eff"]])
        st.markdown(f"**[서·논술형 3] 결과:** {score_3}/4 항목 통과")
        st.write(f"- 시각 연출: {'✅ 적합' if res1['3-vis'] else '❌ 부적절 (혼자/독립 환경 특성 부족)'}")
        st.write(f"- 시각 효과 결론: {'✅ 명확' if res1['3-vis-eff'] else '❌ 결론 방향 모호 (효율/전달 누락)'}")
        st.write(f"- 청각 연출: {'✅ 적합' if res1['3-aud'] else '❌ 부적절 (고요함/정적 특성 부족)'}")
        st.write(f"- 청각 효과 결론: {'✅ 명확' if res1['3-aud_eff'] else '❌ 결론 방향 모호 (환경/몰입 누락)'}")

# -------------------------------------------------------------------------
# Tab 2 & 3 코드는 확장성 확보를 위해 세트 1과 동일한 구조의 플레이스홀더 구성
# -------------------------------------------------------------------------
with tabs[1]:
    st.header("✏️ [실전 적용-2] 겨울철 불청객 '정전기'")
    st.warning("세트 2 채점 엔진 백엔드 모듈 연결 준비 중 (세트 1과 로직 구조 동일)")
    st.markdown("""
    **[선택지별 모범 답안 프리뷰]**
    *   **서논술형 2 (1) 정의 선택 시:** 정전기란 전하가 정지 상태로 있어 그 분포가 시간적으로 변화하지 않는 전기를 말한다. (정의)
    *   **서논술형 2 (2) 비교/대조 선택 시:** 우리가 실생활에서 쓰는 전기가 흐르는 물이라면, 정전기는 높은 곳에 고여 있는 물과 같다. (비교)
    """)

with tabs[2]:
    st.header("✏️ [실전 적용-3] 생성형 인공 지능과 인간의 예술")
    st.warning("세트 3 채점 엔진 백엔드 모듈 연결 준비 중 (세트 1과 로직 구조 동일)")
    st.markdown("""
    **[오개념 방지 로직 프리뷰]**
    *   인공 지능 예술을 설명할 때 '작가의 경험', '감정과 철학'을 주체로 넣는 논리 방향 오류 검출 시 자동 0점 감점 처리 매커니즘 활성화 예정.
    """)