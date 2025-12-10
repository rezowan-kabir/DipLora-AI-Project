# ai_service.py - SIMPLE VERSION (তোমার জন্য)

print("🤖 Loading AI Service...")

# প্রথমে মক ভার্সন তৈরি করি
class AIService:
    def __init__(self):
        print("✅ AI Service Created (Mock Mode)")
        self.mock_mode = True
    
    def summarize_text(self, text: str, language: str = "bangla"):
        """সহজ AI সামারি ফাংশন"""
        
        if language == "bangla":
            response = f"""
📝 **AI সারমর্ম:**
তুমি লিখেছ: "{text[:50]}..."

🔑 **গুরুত্বপূর্ণ পয়েন্ট:**
• এটি একটি গুরুত্বপূর্ণ বিষয়
• প্র্যাকটিস করা জরুরি
• রেগুলার পড়াশোনা দরকার

💡 **পরামর্শ:**
দৈনিক ১ ঘন্টা অনুশীলন করো।
            """
        else:
            response = f"""
📝 **AI Summary:**
You wrote: "{text[:50]}..."

🔑 **Key Points:**
• This is an important topic
• Practice is essential
• Regular study needed

💡 **Advice:**
Practice 1 hour daily.
            """
        
        return {
            "success": True,
            "notes": response,
            "language": language,
            "mode": "mock"
        }

# AI সার্ভিস তৈরি
ai_service = AIService()
print("🎯 AI Service Ready to Use!")