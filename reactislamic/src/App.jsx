import { useState, useEffect, useRef } from "react";

export default function App() {
  const getBrowserLang = () => {
    if (typeof navigator !== "undefined") {
      const lang = navigator.language || navigator.userLanguage || "en-US";
      return lang.startsWith("ar") ? "ar-SA" : "en-US";
    }
    return "en-US";
  };

  const [recognitionLang, setRecognitionLang] = useState(getBrowserLang());
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState(() => {
    return recognitionLang === "ar-SA"
      ? [{ from: "ai", text: "السلام عليكم! اسألني أي سؤال إسلامي." }]
      : [{ from: "ai", text: "Assalamu Alaikum! Ask me any Islamic question." }];
  });
  const [isTyping, setIsTyping] = useState(false);
  const [isRecording, setIsRecording] = useState(false);

  const typingIntervalRef = useRef(null);
  const chatWindowRef = useRef(null);
  const recognitionRef = useRef(null);

useEffect(() => {
  const el = chatWindowRef.current;
  if (!el) return;

  const isNearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 100;

  if (isNearBottom) {
    el.scrollTop = el.scrollHeight;
  }
}, [messages]);


  useEffect(() => {
    if (!("webkitSpeechRecognition" in window) && !("SpeechRecognition" in window)) {
      alert("Speech Recognition API not supported in this browser.");
      return;
    }

    if (recognitionRef.current) {
      recognitionRef.current.onresult = null;
      recognitionRef.current.onend = null;
      recognitionRef.current.onerror = null;
      recognitionRef.current.onstart = null;
      recognitionRef.current.stop();
      recognitionRef.current = null;
    }

    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();

    recognition.lang = recognitionLang;
    recognition.interimResults = true;
    recognition.continuous = true;

    recognition.onstart = () => setIsRecording(true);
    recognition.onend = () => setIsRecording(false);
    recognition.onerror = (event) => {
      console.error("Speech recognition error", event.error);
      setIsRecording(false);
    };

   recognition.onresult = (event) => {
  let transcript = "";
  for (let i = event.resultIndex; i < event.results.length; i++) {
    transcript += event.results[i][0].transcript;
  }
  
  // Clean transcript: trim, replace multiple spaces with single space
  const cleanedTranscript = transcript.trim().replace(/\s+/g, ' ');
  
  setInput(cleanedTranscript);

  if (event.results[event.results.length - 1].isFinal) {
    handleSend(cleanedTranscript);
    setInput("");
  }
};

    recognitionRef.current = recognition;
  }, [recognitionLang]);

  const typeMessage = (fullText, callback) => {
    let i = 0;
    setIsTyping(true);
    typingIntervalRef.current = setInterval(() => {
      i++;
      setMessages((msgs) => {
        const newMsgs = [...msgs];
        newMsgs[newMsgs.length - 1].text = fullText.slice(0, i);
        return newMsgs;
      });
      if (i === fullText.length) {
        clearInterval(typingIntervalRef.current);
        setIsTyping(false);
        if (callback) callback();
      }
    }, 30);
  };

  const handleSend = async (overrideInput = null) => {
    if (isTyping) return;

    let question = typeof overrideInput === "string" ? overrideInput.trim() : input.trim();
    if (!question) return;

    const userMsg = { from: "user", text: question };
    setMessages((msgs) => [...msgs, userMsg]);
    setInput("");
    setMessages((msgs) => [...msgs, { from: "ai", text: "" }]);

    try {
      const response = await fetch("http://localhost:4000/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });

      const data = await response.json();

      if (data.answer) {
        typeMessage(data.answer);
      } else {
        typeMessage(
          recognitionLang === "ar-SA"
            ? "عذراً، لم أتمكن من العثور على إجابة."
            : "Sorry, I couldn't find an answer."
        );
      }
    } catch (error) {
      console.error("Error fetching AI answer:", error);
      typeMessage(
        recognitionLang === "ar-SA"
          ? "حدث خطأ في الاتصال بالخادم. يرجى المحاولة لاحقاً."
          : "Error contacting server. Please try again later."
      );
    }
  };

  const toggleRecording = () => {
    if (!recognitionRef.current) return;
    if (isRecording) {
      recognitionRef.current.stop();
    } else {
      try {
        recognitionRef.current.start();
      } catch {
        // prevent double start error
      }
    }
  };

  return (
    <div className="app-container" role="main" aria-label="Islamic AI Assistant Chat">
      <h1>
        {recognitionLang === "ar-SA"
          ? "🌙 مساعد إسلامي ذكي"
          : "🌙 Islamic AI Assistant"}
      </h1>

      <div
        className="chat-window"
        aria-live="polite"
        aria-relevant="additions"
        ref={chatWindowRef}
      >
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`chat-message ${msg.from === "user" ? "user" : "ai"}`}
            role="article"
            aria-label={
              recognitionLang === "ar-SA"
                ? msg.from === "user"
                  ? "رسالة المستخدم"
                  : "رسالة المساعد"
                : msg.from === "user"
                ? "User message"
                : "Assistant message"
            }
            aria-live={msg.from === "ai" ? "polite" : undefined}
          >
            {typeof msg.text === "string" ? (
  <span
    dangerouslySetInnerHTML={{
      __html: msg.text.replace(/\n/g, "<br />"),
    }}
  />
) : (
  <TypingDots />
)}
          </div>
        ))}
      </div>

      <div className="chat-input-area">
        <input
          type="text"
          aria-label={recognitionLang === "ar-SA" ? "اكتب سؤالك" : "Type your question"}
          placeholder={
            recognitionLang === "ar-SA"
              ? "اسأل سؤالك الإسلامي..."
              : "Ask your Islamic question..."
          }
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") handleSend();
          }}
          disabled={isTyping || isRecording}
        />
        <button
          onClick={() => handleSend()}
          className="ask-btn"
          disabled={isTyping || isRecording}
        >
          {recognitionLang === "ar-SA" ? "إرسال" : "Send"}
        </button>
        <button
          onClick={toggleRecording}
          className={`mic-btn ${isRecording ? "recording" : ""}`}
          aria-label={
            isRecording
              ? recognitionLang === "ar-SA"
                ? "إيقاف التسجيل"
                : "Stop recording"
              : recognitionLang === "ar-SA"
              ? "بدء التسجيل"
              : "Start recording"
          }
          title={
            isRecording
              ? recognitionLang === "ar-SA"
                ? "إيقاف التسجيل"
                : "Stop recording"
              : recognitionLang === "ar-SA"
              ? "بدء التسجيل"
              : "Start recording"
          }
        >
          🎤
        </button>
      </div>

      <footer>
        {recognitionLang === "ar-SA"
          ? "📚 مستند على مصادر أهل السنة | صنع بمحبة ❤️"
          : "📚 Based on authentic Sunni sources | Built with ❤️"}
      </footer>
    </div>
  );
}

function TypingDots() {
  return (
    <span className="typing-dots" aria-label="Assistant is typing">
      <span>.</span>
      <span>.</span>
      <span>.</span>
    </span>
  );
}
