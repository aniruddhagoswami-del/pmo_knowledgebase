import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowUp, Sparkles, User } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { api } from '../api';

export const Chat = () => {
    const [query, setQuery] = useState('');
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);
    const messagesEndRef = useRef(null);
    const textAreaRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, loading]);

    useEffect(() => {
        if (textAreaRef.current) {
            textAreaRef.current.style.height = "auto";
            textAreaRef.current.style.height = Math.min(textAreaRef.current.scrollHeight, 150) + "px";
        }
    }, [query]);

    const handleQuery = async (e) => {
        e.preventDefault();
        if (!query.trim() || loading) return;

        const userMessage = { role: 'user', content: query };
        setMessages(prev => [...prev, userMessage]);
        setQuery('');
        setLoading(true);

        try {
            // Format history: exclude current user message and any error messages
            const history = messages
                .filter(msg => !msg.isError)
                .map(msg => ({
                    role: msg.role === 'assistant' ? 'model' : 'user', // Gemini uses 'model' role
                    content: msg.content
                }));

            const response = await api.query(userMessage.content, history);
            const assistantMessage = {
                role: 'assistant',
                content: response.answer.answer,
                metadata: response.answer.metadata || {} // Ensure metadata exists
            };
            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: 'Error processing request. Please try again.',
                isError: true
            }]);
        } finally {
            setLoading(false);
        }
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleQuery(e);
        }
    };

    return (
        <div className="flex flex-col h-full">
            {/* Header */}
            <div className="px-8 py-6 border-b border-slate-800">
                <h2 className="text-2xl font-bold text-white">Chat</h2>
                <p className="text-sm text-slate-400 mt-1">Ask questions about your documents</p>
            </div>

            {/* Messages Area */}
            <div className="flex-1 overflow-y-auto px-8 py-6 custom-scrollbar">
                {messages.length === 0 && !loading && (
                    <div className="flex flex-col items-center justify-center h-full text-center">
                        <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-indigo-600 to-purple-600 flex items-center justify-center mb-6">
                            <Sparkles className="w-8 h-8 text-white" />
                        </div>
                        <h3 className="text-xl font-semibold text-white mb-2">Ready to assist</h3>
                        <p className="text-slate-400 max-w-md">Ask any question about your uploaded documents</p>
                    </div>
                )}

                <div className="space-y-6 max-w-3xl">
                    {messages.map((msg, index) => (
                        <motion.div
                            key={index}
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className="flex gap-4 items-start"
                        >
                            <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${msg.role === 'assistant'
                                ? 'bg-gradient-to-br from-indigo-600 to-purple-600'
                                : 'bg-slate-700'
                                }`}>
                                {msg.role === 'assistant'
                                    ? <Sparkles className="w-4 h-4 text-white" />
                                    : <User className="w-4 h-4 text-slate-300" />
                                }
                            </div>

                            <div className="flex-1 space-y-2">
                                <div className="font-semibold text-sm text-slate-300">
                                    {msg.role === 'assistant' ? 'AI Assistant' : 'You'}
                                </div>

                                <div className={`prose prose-invert prose-sm max-w-none ${msg.isError ? 'text-red-400' : 'text-slate-200'}`}>
                                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                                </div>

                                {msg.metadata && Object.keys(msg.metadata).length > 0 && (
                                    <div className="flex flex-wrap gap-2 pt-2">
                                        {Object.entries(msg.metadata).map(([key, value]) => key && value && (
                                            <div
                                                key={key}
                                                className="inline-flex items-center gap-1.5 px-2 py-1 rounded-md bg-slate-800/50 border border-slate-700 text-xs"
                                            >
                                                <span className="text-indigo-400 font-medium">{key}:</span>
                                                <span className="text-slate-400 truncate max-w-[150px]">{value}</span>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </motion.div>
                    ))}

                    {loading && (
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className="flex gap-4 items-start"
                        >
                            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-600 to-purple-600 flex items-center justify-center shrink-0">
                                <Sparkles className="w-4 h-4 text-white animate-pulse" />
                            </div>
                            <div className="flex-1">
                                <div className="font-semibold text-sm text-slate-300 mb-2">AI Assistant</div>
                                <div className="flex gap-1">
                                    <div className="w-2 h-2 bg-slate-600 rounded-full animate-bounce" style={{ animationDelay: '0s' }} />
                                    <div className="w-2 h-2 bg-slate-600 rounded-full animate-bounce" style={{ animationDelay: '0.15s' }} />
                                    <div className="w-2 h-2 bg-slate-600 rounded-full animate-bounce" style={{ animationDelay: '0.3s' }} />
                                </div>
                            </div>
                        </motion.div>
                    )}
                    <div ref={messagesEndRef} />
                </div>
            </div>

            {/* Input Area */}
            <div className="px-8 py-6 border-t border-slate-800">
                <form onSubmit={handleQuery} className="relative max-w-3xl">
                    <div className="relative bg-[#1a1a1a] rounded-2xl shadow-lg border border-slate-700 focus-within:border-indigo-500 transition-colors">
                        <textarea
                            ref={textAreaRef}
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            onKeyDown={handleKeyDown}
                            placeholder="Ask a question..."
                            rows={1}
                            className="w-full bg-transparent text-white placeholder-slate-500 px-5 py-4 pr-14 rounded-2xl outline-none resize-none custom-scrollbar text-sm"
                        />

                        <button
                            type="submit"
                            disabled={!query.trim() || loading}
                            className={`absolute right-2 bottom-2 w-9 h-9 rounded-xl flex items-center justify-center transition-all ${query.trim() && !loading
                                ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white hover:from-indigo-500 hover:to-purple-500'
                                : 'bg-slate-700 text-slate-500'
                                }`}
                        >
                            <ArrowUp className="w-5 h-5" />
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};
