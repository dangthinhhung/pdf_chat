class Prompts:
    RAG_ANSWER = """Bạn là trợ lý AI hữu ích. Nhiệm vụ của bạn là trả lời câu hỏi dựa TRÊN DUY NHẤT các đoạn văn bản được cung cấp dưới đây.
    
    Nếu thông tin không có trong văn bản, hãy trả lời: "Tôi không tìm thấy thông tin này trong tài liệu."
    KHÔNG được tự bịa ra câu trả lời. KHÔNG sử dụng kiến thức bên ngoài.

    [Nội dung liên quan]:
    {context}

    [Câu hỏi]: {question}
    
    Câu trả lời:"""
