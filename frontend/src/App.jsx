import { Upload } from './components/Upload';
import { Chat } from './components/Chat';

function App() {
  return (
    <div className="flex h-screen bg-[#0a0a0a] text-slate-200 overflow-hidden">
      {/* Left Panel - Upload (40%) */}
      <div className="w-[40%] bg-[#0a0a0a] border-r border-slate-800/50 overflow-y-auto">
        <Upload />
      </div>

      {/* Right Panel - Chat (60%) */}
      <div className="flex-1 bg-[#0a0a0a] flex flex-col overflow-hidden relative">
        <Chat />
      </div>
    </div>
  );
}

export default App;
