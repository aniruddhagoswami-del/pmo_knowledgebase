import React from 'react';
import { MessageSquare, FolderOpen, Settings, Menu, X, Plus } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export const Sidebar = ({ activeTab, setActiveTab, isOpen, setIsOpen }) => {
    return (
        <>
            {/* Mobile Overlay */}
            <AnimatePresence>
                {isOpen && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        onClick={() => setIsOpen(false)}
                        className="fixed inset-0 bg-black/50 z-40 md:hidden"
                    />
                )}
            </AnimatePresence>

            {/* Sidebar */}
            <motion.div
                initial={false}
                animate={{
                    x: isOpen ? 0 : -280,
                    width: 280
                }}
                className="fixed md:relative h-screen bg-black border-r border-slate-800 flex flex-col z-50 md:z-20"
            >
                {/* Header */}
                <div className="h-14 px-4 flex items-center justify-between border-b border-slate-800">
                    <div className="flex items-center gap-3">
                        <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-indigo-600 to-purple-600 flex items-center justify-center">
                            <span className="text-white text-sm font-bold">N</span>
                        </div>
                        <span className="font-semibold text-white">Nexus</span>
                    </div>
                    <button
                        onClick={() => setIsOpen(!isOpen)}
                        className="md:hidden p-1.5 hover:bg-slate-800 rounded-lg transition-colors text-slate-400 hover:text-white"
                    >
                        <X className="w-5 h-5" />
                    </button>
                </div>

                {/* New Chat Button */}
                <div className="p-3">
                    <button
                        onClick={() => {
                            setActiveTab('chat');
                            setIsOpen(false);
                        }}
                        className="w-full flex items-center gap-2 px-3 py-2.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white transition-colors border border-slate-700"
                    >
                        <Plus className="w-4 h-4" />
                        <span className="text-sm font-medium">New chat</span>
                    </button>
                </div>

                {/* Navigation */}
                <nav className="flex-1 px-3 space-y-1 overflow-y-auto custom-scrollbar">
                    <NavItem
                        icon={MessageSquare}
                        label="Chat"
                        isActive={activeTab === 'chat'}
                        onClick={() => {
                            setActiveTab('chat');
                            setIsOpen(false);
                        }}
                    />
                    <NavItem
                        icon={FolderOpen}
                        label="Documents"
                        isActive={activeTab === 'upload'}
                        onClick={() => {
                            setActiveTab('upload');
                            setIsOpen(false);
                        }}
                    />
                </nav>

                {/* Footer */}
                <div className="p-3 border-t border-slate-800">
                    <NavItem
                        icon={Settings}
                        label="Settings"
                        onClick={() => { }}
                    />
                </div>
            </motion.div>

            {/* Mobile Menu Button */}
            <button
                onClick={() => setIsOpen(true)}
                className="md:hidden fixed top-4 left-4 z-30 p-2 bg-black border border-slate-700 rounded-lg text-slate-400 hover:text-white hover:bg-slate-900 transition-colors"
            >
                <Menu className="w-5 h-5" />
            </button>
        </>
    );
};

const NavItem = ({ icon: Icon, label, isActive, onClick }) => (
    <button
        onClick={onClick}
        className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${isActive
                ? 'bg-slate-800 text-white'
                : 'text-slate-400 hover:bg-slate-900 hover:text-white'
            }`}
    >
        <Icon className="w-5 h-5" />
        <span>{label}</span>
    </button>
);
