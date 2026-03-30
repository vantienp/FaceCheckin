import { useState } from 'react';
import CameraView from './CameraView';
import { checkinService } from '../services/api';
import { 
  Loader2, 
  CheckCircle2, 
  XCircle, 
  History, 
  ShieldCheck, 
  UserCircle2,
  Zap
} from 'lucide-react';

interface CheckinResult {
  status: string;
  employee_id?: string;
  name?: string;
  score?: number;
  confidence?: number; // Keep for backward compatibility if needed but prefer score
  is_live?: boolean;
  reason?: string;
}

export default function CheckinView() {
  const [result, setResult] = useState<CheckinResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState<CheckinResult[]>([]);

  const handleCapture = async (file: File) => {
    setLoading(true);
    setResult(null);
    try {
      const data = await checkinService.processFile(file);
      setResult(data);
      // All results to history
      setHistory(prev => [data, ...prev].slice(0, 10));
    } catch (error) {
      console.error('Checkin error:', error);
      const errorResult = { status: 'ERROR', reason: 'Không thể kết nối đến máy chủ' };
      setResult(errorResult);
      setHistory(prev => [errorResult, ...prev].slice(0, 10));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-7xl animate-in fade-in slide-in-from-bottom-6 duration-700">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 w-full items-stretch">
        
        {/* Main Section: Camera (Bento Column 1) */}
        <div className="lg:col-span-8 flex flex-col">
          <div className="bento-card p-6 h-full flex flex-col items-center justify-center relative overflow-hidden group">
            <div className="absolute top-0 left-0 w-32 h-32 bg-blue-500/5 rounded-br-[4rem] -ml-8 -mt-8" />
            <CameraView onCapture={handleCapture} isProcessing={loading} />
          </div>
        </div>

        {/* Info Section: Stats & Tips (Bento Column 2) */}
        <div className="lg:col-span-4 flex flex-col gap-8">
          
          {/* Status Card */}
          <div className="bento-card p-8 bg-gradient-to-br from-slate-900 to-slate-800 text-white border-none shadow-2xl shadow-slate-200">
             <div className="flex items-center gap-3 mb-6 opacity-60">
                <ShieldCheck size={20} className="text-blue-400" />
                <span className="text-[10px] font-black uppercase tracking-[0.2em]">Bảo mật hệ thống</span>
             </div>
             
             {!result && !loading && (
               <div className="flex flex-col gap-2">
                  <h3 className="text-2xl font-black tracking-tight">Hệ thống sẵn sàng</h3>
                  <p className="text-slate-400 text-sm font-medium">Vui lòng căn chỉnh khuôn mặt để bắt đầu điểm danh tự động.</p>
               </div>
             )}

             {loading && (
                <div className="flex flex-col gap-4">
                   <div className="flex items-center gap-4">
                      <Loader2 className="animate-spin text-blue-400" size={32} />
                      <h3 className="text-2xl font-black tracking-tight">Đang quét...</h3>
                   </div>
                   <p className="text-slate-400 text-sm font-medium italic">Đang phân tích các đặc điểm sinh trắc học...</p>
                </div>
             )}

             {result && result.status === 'SUCCESS' && (
                <div className="animate-in fade-in zoom-in duration-500">
                   <div className="flex items-center gap-4 mb-4">
                      <div className="bg-emerald-500 p-2 rounded-xl shadow-lg shadow-emerald-500/20">
                         <CheckCircle2 size={24} className="text-white" />
                      </div>
                      <h3 className="text-2xl font-black tracking-tight text-emerald-400 uppercase">Xác thực thành công</h3>
                   </div>
                   <p className="text-slate-300 font-bold text-lg mb-1">{result.name}</p>
                   <p className="text-slate-500 text-xs font-black uppercase tracking-widest mb-6">ID: {result.employee_id}</p>
                   
                   <div className="grid grid-cols-2 gap-3">
                      <div className="bg-white/5 p-3 rounded-2xl border border-white/5">
                         <p className="text-[10px] text-slate-500 font-black uppercase tracking-widest mb-1">Tin cậy</p>
                         <p className="text-xl font-black text-blue-400">
                            {result.score ? (result.score * 100).toFixed(0) : (result.confidence ? (result.confidence * 100).toFixed(0) : '100')}%
                         </p>
                      </div>
                      <div className="bg-white/5 p-3 rounded-2xl border border-white/5">
                         <p className="text-[10px] text-slate-500 font-black uppercase tracking-widest mb-1">Thực thể</p>
                         <p className="text-xl font-black text-emerald-400">REAL</p>
                      </div>
                   </div>
                </div>
             )}

             {result && result.status !== 'SUCCESS' && (
                <div className="animate-in shake duration-500">
                   <div className="flex items-center gap-4 mb-4">
                      <div className="bg-rose-500 p-2 rounded-xl shadow-lg shadow-rose-500/20">
                         <XCircle size={24} className="text-white" />
                      </div>
                      <h3 className="text-2xl font-black tracking-tight text-rose-400 uppercase">Thất bại</h3>
                   </div>
                   <p className="text-rose-200 text-sm font-medium leading-relaxed italic bg-white/5 p-4 rounded-2xl border border-white/5">
                      "{result.reason || 'Khuôn mặt không hợp lệ'}"
                   </p>
                </div>
             )}
          </div>

          {/* History / Activity Card */}
          <div className="bento-card p-8 flex-1">
             <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-3">
                   <History size={20} className="text-slate-400" />
                   <h4 className="text-xs font-black uppercase tracking-[0.2em] text-slate-400">Lịch sử gần đây</h4>
                </div>
                <Zap size={16} className="text-amber-400 animate-pulse" />
             </div>

             <div className="space-y-6">
                {history.length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-10 opacity-20">
                     <UserCircle2 size={48} className="mb-2" />
                     <p className="text-xs font-black uppercase tracking-widest">Chưa có dữ liệu</p>
                  </div>
                ) : (
                  history.map((item, idx) => (
                    <div key={idx} className="flex items-center gap-4 group cursor-default animate-in slide-in-from-left duration-500" style={{ animationDelay: `${idx * 100}ms` }}>
                       <div className="w-10 h-10 rounded-full bg-blue-50 flex items-center justify-center border border-blue-100 group-hover:bg-blue-600 group-hover:text-white transition-all duration-300">
                          <UserCircle2 size={20} />
                       </div>
                       <div className="flex-1 overflow-hidden">
                          <p className="font-black text-sm text-slate-800 truncate">{item.name}</p>
                          <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest truncate">{new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})} • ID: {item.employee_id}</p>
                       </div>
                       <div className="w-2 h-2 rounded-full bg-emerald-500 shadow-sm shadow-emerald-200" />
                    </div>
                  ))
                )}
             </div>
          </div>

          {/* Tips Card */}
          <div className="bento-card p-6 bg-blue-50 border-blue-100 shadow-blue-100/20">
             <div className="flex gap-4">
                <div className="bg-blue-600 p-2 rounded-xl text-white shadow-lg shadow-blue-200 h-fit">
                   <Zap size={18} />
                </div>
                <div>
                   <p className="text-blue-900 font-black text-xs uppercase tracking-widest mb-1">Mẹo nhỏ</p>
                   <p className="text-blue-700 text-xs font-medium leading-relaxed">
                      Đứng thẳng, bỏ kính râm và đảm bảo đủ ánh sáng để hệ thống AI làm việc tốt nhất.
                   </p>
                </div>
             </div>
          </div>

        </div>
      </div>
    </div>
  );
}