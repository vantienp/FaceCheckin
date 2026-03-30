import { useState, useRef } from 'react';
import { checkinService } from './services/api';
import CameraView from './components/CameraView';
import type { CameraViewRef } from './components/CameraView';
import EnrollmentPanel from './components/EnrollmentPanel';
import ResultPanel from './components/ResultPanel';
import SettingsView from './components/SettingsView';
import { ShieldCheck, LayoutGrid, Settings, LogOut } from 'lucide-react';

interface CheckinResult {
  status: string;
  employee_id?: string;
  name?: string;
  score?: number;
  confidence?: number;
  is_live?: boolean;
  reason?: string;
}

function App() {
  const [view, setView] = useState<'dashboard' | 'admin'>('dashboard');
  const [isEnrollMode, setIsEnrollMode] = useState(false);
  const [lastResult, setLastResult] = useState<CheckinResult | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [history, setHistory] = useState<CheckinResult[]>([]);
  const [enrollFiles, setEnrollFiles] = useState<(File | null)[]>([null, null, null, null, null]);

  const cameraRef = useRef<CameraViewRef>(null);

  const handleCapture = async (file: File) => {
    setIsProcessing(true);
    setLastResult(null);
    try {
      const data = await checkinService.processFile(file);
      setLastResult(data);
      // Add all results to history (Success, Spam, Unrecognized, Failed)
      setHistory(prev => [data, ...prev].slice(0, 10));
    } catch (error) {
      console.error('Checkin error:', error);
      const errorResult = { status: 'ERROR', reason: 'Mất kết nối máy chủ AI' };
      setLastResult(errorResult);
      setHistory(prev => [errorResult, ...prev].slice(0, 10));
    } finally {
      setIsProcessing(false);
    }
  };

  const handleEnrollCapture = (file: File) => {
    setEnrollFiles(prev => {
      const next = [...prev];
      const emptyIdx = next.findIndex(f => f === null);
      if (emptyIdx !== -1) next[emptyIdx] = file;
      return next;
    });
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-inter text-slate-900 overflow-x-hidden">

      <header className="w-full bg-white/70 backdrop-blur-xl border-b border-slate-200/50 sticky top-0 z-50 px-8 py-4 flex justify-between items-center shadow-sm">
        <div className="flex items-center gap-4 cursor-pointer" onClick={() => { setView('dashboard'); setIsEnrollMode(false); }}>
          <div className="bg-blue-600 p-2.5 rounded-2xl shadow-xl shadow-blue-200">
             <ShieldCheck className="text-white" size={24} />
          </div>
          <div>
            <h1 className="text-xl font-black tracking-tighter leading-none mb-1 uppercase">Mebisoft <span className="text-blue-600 italic">Biometric</span></h1>
            <div className="flex items-center gap-2">
               <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
               <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest">Protocol v1.0 • Node Active</p>
            </div>
          </div>
        </div>

        <div className="hidden lg:flex items-center bg-slate-100/80 p-1.5 rounded-2xl border border-slate-200/50">
           <button 
             onClick={() => { setView('dashboard'); setIsEnrollMode(false); }}
             className={`flex items-center gap-2 px-6 py-2.5 rounded-xl font-black text-[10px] uppercase tracking-widest transition-all ${view === 'dashboard' && !isEnrollMode ? 'bg-white text-blue-600 shadow-md ring-1 ring-slate-100' : 'text-slate-400 hover:text-slate-600'}`}
           >
              <LayoutGrid size={14} /> Bảng điều khiển
           </button>
           <button 
             onClick={() => setView('admin')}
             className={`flex items-center gap-2 px-6 py-2.5 rounded-xl font-black text-[10px] uppercase tracking-widest transition-all ${view === 'admin' ? 'bg-white text-blue-600 shadow-md ring-1 ring-slate-100' : 'text-slate-400 hover:text-slate-600'}`}
           >
              <Settings size={14} /> Cấu hình
           </button>
        </div>

        <button className="p-3 rounded-2xl bg-slate-100 text-slate-400 hover:bg-rose-50 hover:text-rose-500 transition-all active:scale-90">
           <LogOut size={20} />
        </button>
      </header>

      <main className="flex-1 w-full max-w-[1920px] mx-auto p-6 md:p-10">
        {view === 'dashboard' ? (
          <div className="grid grid-cols-1 md:grid-cols-12 xl:grid-cols-12 gap-6 md:gap-10 items-stretch">
            {/* Cột Trái: Đăng ký */}
            <section className="md:col-span-4 xl:col-span-3 h-full min-h-[650px] z-10">
              <EnrollmentPanel 
                  files={enrollFiles}
                  onCapture={() => cameraRef.current?.capture()}
                  onReset={() => {
                    setEnrollFiles([null, null, null, null, null]);
                    setIsEnrollMode(false);
                  }}
                  onStart={() => setIsEnrollMode(true)}
                  isCapturing={false}
              />
            </section>

            {/* Cột Giữa: Camera */}
            <section className="md:col-span-8 xl:col-span-6 flex flex-col gap-8 h-full z-0 order-first md:order-none">
              <div className="bento-card p-6 md:p-10 flex flex-col items-center justify-center relative overflow-hidden bg-white min-h-[500px] md:min-h-[700px] shadow-[0_30px_100px_rgba(0,0,0,0.1)] border-slate-100">
                  <div className="absolute top-0 right-0 w-96 h-96 bg-blue-500/5 rounded-bl-[12rem] -mr-32 -mt-32 pointer-events-none" />

                  <CameraView 
                    ref={cameraRef}
                    onCapture={(file) => {
                      if (isEnrollMode) {
                        handleEnrollCapture(file);
                      } else {
                        handleCapture(file);
                      }
                    }} 
                    isProcessing={isProcessing} 
                  />

                  <div className="mt-10 flex items-center gap-4 px-8 py-4 rounded-[2rem] bg-slate-50 border border-slate-100 shadow-sm">
                    <div className={`w-2 h-2 rounded-full animate-ping ${isEnrollMode ? 'bg-amber-500' : 'bg-emerald-500'}`} />
                    <p className="text-[11px] font-black text-slate-400 uppercase tracking-[0.25em]">
                      {isEnrollMode ? 'Enrollment Mode Active' : 'Secure Biometric Link Established'}
                    </p>
                  </div>
              </div>
            </section>
            {/* Cột Phải: Kết quả & Lịch sử */}
            <section className="md:col-span-12 xl:col-span-3 flex flex-col min-h-[650px] z-10">
              <ResultPanel 
                  result={lastResult} 
                  loading={isProcessing} 
                  history={history} 
              />
            </section>
          </div>
        ) : (
          <SettingsView />
        )}
      </main>

      <footer className="w-full bg-white border-t border-slate-200/50 py-8 px-12 flex justify-between items-center text-slate-400 text-[9px] font-black uppercase tracking-[0.3em]">
         <p>Mebisoft AI Lab &copy; 2026</p>
         <div className="flex gap-8">
            <a href="#" className="hover:text-blue-600 transition-colors">Documentation</a>
            <a href="#" className="hover:text-blue-600 transition-colors">Safety Protocol</a>
         </div>
      </footer>

    </div>
  );
}

export default App;