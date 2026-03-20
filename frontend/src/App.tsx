import { useState, useRef } from 'react';
import { checkinService } from './services/api';
import CameraView from './components/CameraView';
import type { CameraViewRef } from './components/CameraView';
import EnrollmentPanel from './components/EnrollmentPanel';
import ResultPanel from './components/ResultPanel';
import { ShieldCheck, LayoutGrid, Settings, LogOut } from 'lucide-react';

interface CheckinResult {
  status: string;
  employee_id?: string;
  name?: string;
  confidence?: number;
  is_live?: boolean;
  reason?: string;
}

function App() {
  const [lastResult, setLastResult] = useState<CheckinResult | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [history, setHistory] = useState<CheckinResult[]>([]);
  const [enrollFiles, setEnrollFiles] = useState<(File | null)[]>([null, null, null, null, null]);
  
  const cameraRef = useRef<CameraViewRef>(null);

  const handleCapture = async (file: File) => {
    // Nếu đang ở bước chụp Enrollment thì lưu file, không gọi checkin
    // Tuy nhiên để tách bạch, ta dùng một trigger từ Panel
    setIsProcessing(true);
    setLastResult(null);
    try {
      const data = await checkinService.processFile(file);
      setLastResult(data);
      if (data.status === 'SUCCESS') {
        setHistory(prev => [data, ...prev].slice(0, 10));
      }
    } catch (error) {
      console.error('Checkin error:', error);
      setLastResult({ status: 'ERROR', reason: 'Mất kết nối máy chủ AI' });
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
        <div className="flex items-center gap-4">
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
           <button className="flex items-center gap-2 px-6 py-2.5 rounded-xl font-black text-[10px] uppercase tracking-widest bg-white text-blue-600 shadow-md ring-1 ring-slate-100">
              <LayoutGrid size={14} /> Bảng điều khiển
           </button>
           <button className="flex items-center gap-2 px-6 py-2.5 rounded-xl font-black text-[10px] uppercase tracking-widest text-slate-400 hover:text-slate-600 transition-all">
              <Settings size={14} /> Cấu hình
           </button>
        </div>

        <button className="p-3 rounded-2xl bg-slate-100 text-slate-400 hover:bg-rose-50 hover:text-rose-500 transition-all active:scale-90">
           <LogOut size={20} />
        </button>
      </header>

      <main className="flex-1 w-full max-w-[1920px] mx-auto p-6 md:p-10 grid grid-cols-1 md:grid-cols-12 xl:grid-cols-12 gap-6 md:gap-10 items-stretch">
        
        {/* Cột Trái: Đăng ký */}
        <section className="md:col-span-4 xl:col-span-3 h-full min-h-[650px] z-10">
           <EnrollmentPanel 
              files={enrollFiles}
              onCapture={() => cameraRef.current?.capture()}
              onReset={() => setEnrollFiles([null, null, null, null, null])}
              isCapturing={false}
           />
        </section>

        {/* Cột Giữa: Camera (Luôn dùng cho cả 2 chế độ) */}
        <section className="md:col-span-8 xl:col-span-6 flex flex-col gap-8 h-full z-0 order-first md:order-none">
           <div className="bento-card p-6 md:p-10 flex flex-col items-center justify-center relative overflow-hidden bg-white min-h-[500px] md:min-h-[700px] shadow-[0_30px_100px_rgba(0,0,0,0.1)] border-slate-100">
              <div className="absolute top-0 right-0 w-96 h-96 bg-blue-500/5 rounded-bl-[12rem] -mr-32 -mt-32 pointer-events-none" />
              
              <CameraView 
                ref={cameraRef}
                onCapture={(file) => {
                  // Nếu mảng enrollFiles còn trống thì ưu tiên điền vào mảng đó nếu đang active mode (logic đơn giản: nếu có f === null)
                  const hasEmptyEnroll = enrollFiles.some(f => f === null);
                  // Tuy nhiên để chính xác, ta nên kiểm tra xem người dùng có đang nhấn "Chụp tư thế" không. 
                  // Ở đây handle chung:
                  if (hasEmptyEnroll && enrollFiles.filter(f => f !== null).length < 5) {
                    handleEnrollCapture(file);
                  } else {
                    handleCapture(file);
                  }
                }} 
                isProcessing={isProcessing} 
              />
              
              <div className="mt-10 flex items-center gap-4 px-8 py-4 rounded-[2rem] bg-slate-50 border border-slate-100 shadow-sm">
                 <div className="w-2 h-2 rounded-full bg-emerald-500 animate-ping" />
                 <p className="text-[11px] font-black text-slate-400 uppercase tracking-[0.25em]">Secure Biometric Link Established</p>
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