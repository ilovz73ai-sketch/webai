try:
    import google.generativeai as genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False


class AIAnalyst:
    def __init__(self, api_key):
        if HAS_GENAI:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

    def analyze_news(self, articles):
        if not HAS_GENAI:
            return "⚠️ Google Generative AI library is not installed. This is a mock response because `grpcio` (a dependency) could not be installed on your system (ARM64 Windows). Please install Microsoft C++ Build Tools to enable full AI functionality."

        if not articles:
            return "최근 3일간 수집된 뉴스가 없습니다."

        # Prepare context for the model
        articles_text = ""
        for i, article in enumerate(articles):
            articles_text += f"{i+1}. [{article['source']}] {article['title']} ({article['link']})\n"
            # Limit summary length to avoid token limits if necessary, though 1.5 Flash has large context
            summary_snippet = article['summary'][:200] + "..." if len(article['summary']) > 200 else article['summary']
            articles_text += f"   Summary: {summary_snippet}\n\n"

        system_prompt = """
        너는 전문 IT 시니어 기자다. 주어진 3일간의 뉴스 데이터를 바탕으로 '오늘의 IT 보고서'를 마크다운 형식으로 작성하라. 
        반드시 관련 주제별(Topic)로 내용을 묶고, 각 요약 끝에는 참고한 기사의 제목과 [URL]을 명시하라. 
        전체 분량은 A4 1장 내외의 가독성 좋은 스타일로 작성하라.
        
        형식 예시:
        ## 1. [주제]
        내용 요약...
        * 관련 기사: [기사 제목](URL)
        """

        full_prompt = f"{system_prompt}\n\n[뉴스 데이터]\n{articles_text}"

        try:
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            return f"AI 분석 중 오류가 발생했습니다: {e}"
