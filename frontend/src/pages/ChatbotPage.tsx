import { useState } from 'react';
import { Send, Bot, User } from 'lucide-react';
import { aiApi } from '../services/api';
import { cn, getScoreColor } from '../utils/helpers';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  candidates?: { id: string; name: string; match_score?: number; skills?: string[] }[];
}

const SUGGESTIONS = [
  'Show the top 10 Python developers',
  'Who has Docker and AWS experience?',
  'Find candidates with React and Django',
];

export default function ChatbotPage() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: 'Hi! I\'m your HR Assistant. Ask me about candidates, skills, or rankings.' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const sendMessage = async (text: string) => {
    if (!text.trim()) return;
    setMessages(prev => [...prev, { role: 'user', content: text }]);
    setInput('');
    setLoading(true);
    try {
      const { data } = await aiApi.chatbot(text);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.answer,
        candidates: data.candidates,
      }]);
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I couldn\'t process that request.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto h-[calc(100vh-8rem)] flex flex-col">
      <h1 className="text-2xl font-bold mb-4">HR Assistant</h1>

      <div className="flex-1 card overflow-y-auto p-4 space-y-4 mb-4">
        {messages.map((msg, i) => (
          <div key={i} className={cn('flex gap-3', msg.role === 'user' ? 'flex-row-reverse' : '')}>
            <div className={cn('rounded-full p-2 h-fit shrink-0', msg.role === 'user' ? 'bg-brand-100 dark:bg-brand-900' : 'bg-slate-100 dark:bg-slate-800')}>
              {msg.role === 'user' ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
            </div>
            <div className={cn('rounded-2xl px-4 py-2.5 max-w-[80%] text-sm', msg.role === 'user' ? 'bg-brand-600 text-white' : 'bg-slate-100 dark:bg-slate-800')}>
              <p>{msg.content}</p>
              {msg.candidates && msg.candidates.length > 0 && (
                <div className="mt-3 space-y-2">
                  {msg.candidates.map(c => (
                    <a key={c.id} href={`/candidates/${c.id}`} className="block rounded-lg bg-white dark:bg-slate-900 p-3 hover:shadow-sm transition-shadow">
                      <div className="flex justify-between items-center">
                        <span className="font-medium text-slate-900 dark:text-white">{c.name}</span>
                        {c.match_score !== undefined && (
                          <span className={cn('text-xs px-2 py-0.5 rounded', getScoreColor(c.match_score))}>{Math.round(c.match_score)}%</span>
                        )}
                      </div>
                      {c.skills && <p className="text-xs text-slate-500 mt-1">{c.skills.join(', ')}</p>}
                    </a>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex gap-3">
            <div className="rounded-full p-2 bg-slate-100 dark:bg-slate-800"><Bot className="h-4 w-4" /></div>
            <div className="rounded-2xl px-4 py-2.5 bg-slate-100 dark:bg-slate-800 text-sm animate-pulse">Thinking...</div>
          </div>
        )}
      </div>

      <div className="flex flex-wrap gap-2 mb-3">
        {SUGGESTIONS.map(s => (
          <button key={s} onClick={() => sendMessage(s)} className="rounded-full border border-slate-200 dark:border-slate-700 px-3 py-1 text-xs hover:bg-slate-50 dark:hover:bg-slate-800">
            {s}
          </button>
        ))}
      </div>

      <form onSubmit={(e) => { e.preventDefault(); sendMessage(input); }} className="flex gap-2">
        <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Ask about candidates..." className="input flex-1" />
        <button type="submit" disabled={loading} className="btn-primary px-4"><Send className="h-4 w-4" /></button>
      </form>
    </div>
  );
}
