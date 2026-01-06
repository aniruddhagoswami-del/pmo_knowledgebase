import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload as UploadIcon, FileText, CheckCircle, XCircle, Loader2 } from 'lucide-react';
import { api } from '../api';

const CONTEXT_TYPES = [
    { value: "SOP", label: "SOP", color: "bg-blue-500/20 text-blue-400 border-blue-500/30" },
    { value: "template", label: "Template", color: "bg-purple-500/20 text-purple-400 border-purple-500/30" },
    { value: "governance", label: "Governance", color: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30" },
    { value: "best_practice", label: "Best Practice", color: "bg-amber-500/20 text-amber-400 border-amber-500/30" },
    { value: "project_document", label: "Project Doc", color: "bg-rose-500/20 text-rose-400 border-rose-500/30" }
];

export const Upload = () => {
    const [file, setFile] = useState(null);
    const [contextType, setContextType] = useState('project_document');
    const [status, setStatus] = useState('idle');
    const [message, setMessage] = useState('');
    const [dragActive, setDragActive] = useState(false);
    const fileInputRef = useRef(null);

    const handleDrag = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        if (e.dataTransfer.files?.[0]) {
            setFile(e.dataTransfer.files[0]);
            setStatus('idle');
            setMessage('');
        }
    };

    const handleUpload = async () => {
        if (!file) return;
        setStatus('uploading');
        setMessage('');

        try {
            const result = await api.uploadFile(file, contextType);
            setStatus('success');
            setMessage(result.message || 'Document uploaded successfully');
            setTimeout(() => {
                setFile(null);
                setStatus('idle');
                setMessage('');
            }, 3000);
        } catch (error) {
            setStatus('error');
            setMessage(error.response?.data?.detail || 'Upload failed');
        }
    };

    return (
        <div className="flex flex-col h-full p-8">
            {/* Header */}
            <div className="mb-8">
                <h2 className="text-2xl font-bold text-white mb-2">Upload Documents</h2>
                <p className="text-sm text-slate-400">Add documents to your knowledge base</p>
            </div>

            {/* Document Type Selector */}
            <div className="mb-6">
                <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
                    Document Type
                </label>
                <div className="flex flex-wrap gap-2">
                    {CONTEXT_TYPES.map(type => (
                        <button
                            key={type.value}
                            onClick={() => setContextType(type.value)}
                            className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-all ${contextType === type.value
                                    ? type.color
                                    : 'bg-slate-900/50 text-slate-500 border-slate-800 hover:border-slate-700 hover:text-slate-400'
                                }`}
                        >
                            {type.label}
                        </button>
                    ))}
                </div>
            </div>

            {/* Drop Zone */}
            <div
                onClick={() => fileInputRef.current?.click()}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                className={`flex-1 border-2 border-dashed rounded-2xl p-8 cursor-pointer transition-all ${dragActive
                        ? 'border-indigo-500 bg-indigo-500/5'
                        : file
                            ? 'border-emerald-500 bg-emerald-500/5'
                            : 'border-slate-700 hover:border-slate-600 bg-slate-900/30'
                    }`}
            >
                <input
                    type="file"
                    ref={fileInputRef}
                    onChange={(e) => {
                        if (e.target.files[0]) {
                            setFile(e.target.files[0]);
                            setStatus('idle');
                            setMessage('');
                        }
                    }}
                    accept=".pdf,.doc,.docx,.txt,.csv,.json"
                    className="hidden"
                />

                <div className="h-full flex flex-col items-center justify-center text-center">
                    <AnimatePresence mode="wait">
                        {file ? (
                            <motion.div
                                key="file"
                                initial={{ scale: 0.9, opacity: 0 }}
                                animate={{ scale: 1, opacity: 1 }}
                                exit={{ scale: 0.9, opacity: 0 }}
                                className="space-y-4"
                            >
                                <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-emerald-600 to-teal-600 flex items-center justify-center mx-auto">
                                    <FileText className="w-8 h-8 text-white" />
                                </div>
                                <div>
                                    <p className="text-base font-semibold text-white mb-1">{file.name}</p>
                                    <p className="text-sm text-slate-400">{(file.size / 1024).toFixed(2)} KB</p>
                                </div>
                                <button
                                    onClick={(e) => {
                                        e.stopPropagation();
                                        setFile(null);
                                        setStatus('idle');
                                        setMessage('');
                                    }}
                                    className="text-sm text-slate-400 hover:text-white transition-colors underline"
                                >
                                    Remove
                                </button>
                            </motion.div>
                        ) : (
                            <motion.div
                                key="empty"
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                exit={{ opacity: 0 }}
                                className="space-y-4"
                            >
                                <div className="w-16 h-16 rounded-2xl bg-slate-800 flex items-center justify-center mx-auto">
                                    <UploadIcon className="w-8 h-8 text-slate-500" />
                                </div>
                                <div>
                                    <p className="text-base font-medium text-white mb-1">
                                        {dragActive ? 'Drop file here' : 'Click or drag to upload'}
                                    </p>
                                    <p className="text-sm text-slate-500">PDF, DOCX, TXT, CSV, JSON</p>
                                </div>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>
            </div>

            {/* Upload Button */}
            <button
                onClick={handleUpload}
                disabled={!file || status === 'uploading'}
                className={`mt-6 w-full py-3 rounded-xl font-semibold transition-all flex items-center justify-center gap-2 ${!file || status === 'uploading'
                        ? 'bg-slate-800 text-slate-500 cursor-not-allowed'
                        : 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white hover:from-indigo-500 hover:to-purple-500'
                    }`}
            >
                {status === 'uploading' ? (
                    <>
                        <Loader2 className="w-5 h-5 animate-spin" />
                        <span>Processing...</span>
                    </>
                ) : (
                    'Upload Document'
                )}
            </button>

            {/* Status Message */}
            <AnimatePresence>
                {message && (
                    <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        exit={{ opacity: 0, height: 0 }}
                        className={`mt-4 flex items-center gap-2 p-3 rounded-lg text-sm ${status === 'success'
                                ? 'bg-emerald-500/10 text-emerald-400'
                                : 'bg-red-500/10 text-red-400'
                            }`}
                    >
                        {status === 'success' ? (
                            <CheckCircle className="w-4 h-4 shrink-0" />
                        ) : (
                            <XCircle className="w-4 h-4 shrink-0" />
                        )}
                        <span>{message}</span>
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
};
