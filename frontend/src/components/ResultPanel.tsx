import { 
  CheckCircle2, 
  XCircle, 
  History, 
  ShieldCheck, 
  UserCircle2,
  Zap,
  Activity,
  AlertTriangle
} from 'lucide-react';

interface CheckinResult {
  status: string;
  employee_id?: string;
  name?: string;
  score?: number;
  liveness_score?: number;
  is_live?: boolean;
  reason?: string;
  timestamp?: string;
}

interface ResultPanelProps {
  result: CheckinResult | null;
  loading: boolean;
  history: CheckinResult[];
}

export default function ResultPanel({ result, loading, history }: ResultPanelProps) {
  const formatScore = (score?: number) => {
    if (score === undefined || score === null || isNaN(score)) return '---';
    return (score * 100).toFixed(0) + '%';
  };

  return (
    <div className="flex flex-col gap-6 h-full overflow-hidden">
      
      {/* Live Result Bento */}
      <div className={`bento-card p-8 flex flex-col justify-center min-h-[280px] relative overflow-hidden transition-all duration-500 ${result?.status === 'SUCCESS' ? 'ring-4 ring-emerald-500/20 bg-emerald-50/30' : ''}`}>
         <div className="flex items-center gap-3 mb-6 opacity-60">
            <ShieldCheck size={18} className="text-blue-600" />
            <span className="text-[10px] font-black uppercase tracking-[0.2em] text-slate-500">Kết quả nhận diện</span>
         </div>
         
         {!result && !loading && (
           <div className="flex flex-col items-center justify-center py-4 text-center">
              <div className="w-16 h-16 rounded-full bg-slate-50 flex items-center justify-center mb-4 border-2 border-dashed border-slate-200">
                 <Activity size={32} className="text-slate-200 animate-pulse" />
              </div>
              <p className="text-slate-400 text-xs font-black uppercase tracking-widest leading-relaxed">Đang chờ tín hiệu<br/>từ máy quét...</p>
           </div>
         )}

         {loading && (
            <div className="flex flex-col items-center gap-4 text-center">
               <div className="w-12 h-12 border-4 border-blue-600/20 border-t-blue-600 rounded-full animate-spin" />
               <p className="text-slate-800 font-black text-sm uppercase tracking-widest">Đang đối soát...</p>
            </div>
         )}

         {result && result.status === 'SUCCESS' && (
            <div className="animate-in fade-in zoom-in duration-500 flex flex-col items-center text-center">
               <div className="bg-emerald-500 p-3 rounded-2xl shadow-xl shadow-emerald-200 mb-4">
                  <CheckCircle2 size={28} className="text-white" />
               </div>
               <h3 className="text-2xl font-black tracking-tight text-slate-900 mb-1">{result.name}</h3>
               <p className="text-slate-400 text-xs font-black uppercase tracking-widest mb-6 italic">Verified ID: {result.employee_id}</p>
               
               <div className="grid grid-cols-2 gap-3 w-full">
                  <div className="bg-white p-3 rounded-2xl shadow-sm border border-emerald-100">
                     <p className="text-[9px] text-slate-400 font-black uppercase tracking-widest mb-1 leading-none">Score</p>
                     <p className="text-lg font-black text-emerald-600">{formatScore(result.score)}</p>
                  </div>
                  <div className="bg-white p-3 rounded-2xl shadow-sm border border-emerald-100">
                     <p className="text-[9px] text-slate-400 font-black uppercase tracking-widest mb-1 leading-none">Liveness</p>
                     <p className="text-lg font-black text-emerald-600">{formatScore(result.liveness_score)}</p>
                  </div>
               </div>
            </div>
         )}

         {result && result.status === 'SPAM' && (
            <div className="animate-in shake duration-500 flex flex-col items-center text-center">
               <div className="bg-amber-500 p-3 rounded-2xl shadow-xl shadow-amber-200 mb-4">
                  <AlertTriangle size={28} className="text-white" />
               </div>
               <h3 className="text-xl font-black tracking-tight text-amber-600 uppercase mb-2">Cảnh báo Spam</h3>
               <p className="text-amber-600 text-xs font-bold leading-relaxed bg-amber-50 p-4 rounded-2xl border border-amber-100 w-full">
                  {result.reason || 'Thao tác quá nhanh, vui lòng thử lại sau giây lát.'}
               </p>
            </div>
         )}

         {result && result.status !== 'SUCCESS' && result.status !== 'SPAM' && (
            <div className="animate-in shake duration-500 flex flex-col items-center text-center">
               <div className="bg-rose-500 p-3 rounded-2xl shadow-xl shadow-rose-200 mb-4">
                  <XCircle size={28} className="text-white" />
               </div>
               <h3 className="text-xl font-black tracking-tight text-rose-600 uppercase mb-2">Thất bại</h3>
               <p className="text-rose-400 text-xs font-bold leading-relaxed bg-rose-50 p-4 rounded-2xl border border-rose-100 w-full">
                  {result.reason || 'Khuôn mặt không hợp lệ'}
               </p>
            </div>
         )}
      </div>

      {/* History Bento */}
      <div className="bento-card p-8 flex-1 flex flex-col min-h-0">
         <div className="flex items-center justify-between mb-8 shrink-0">
            <div className="flex items-center gap-3">
               <History size={18} className="text-slate-400" />
               <h4 className="text-xs font-black uppercase tracking-[0.2em] text-slate-400 font-inter">Nhật ký</h4>
            </div>
            <div className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
         </div>

         <div className="space-y-5 overflow-y-auto pr-2 custom-scrollbar">
            {history.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-12 opacity-10">
                 <UserCircle2 size={48} className="mb-2" />
                 <p className="text-[10px] font-black uppercase tracking-widest font-inter">Chưa có bản ghi</p>
              </div>
            ) : (
              history.map((item, idx) => (
                <div key={idx} className="flex flex-col gap-1 animate-in slide-in-from-right duration-500" style={{ animationDelay: `${idx * 75}ms` }}>
                  <div className="flex items-center gap-4 group cursor-default">
                    <div className={`w-10 h-10 rounded-2xl flex items-center justify-center border transition-all duration-300 shrink-0 ${
                        item.status === 'SUCCESS' ? 'bg-slate-50 border-slate-100 group-hover:bg-blue-600 group-hover:text-white' : 
                        item.status === 'SPAM' ? 'bg-amber-50 border-amber-100 group-hover:bg-amber-500 group-hover:text-white' : 
                        'bg-rose-50 border-rose-100 group-hover:bg-rose-500 group-hover:text-white'
                    }`}>
                        <UserCircle2 size={20} />
                    </div>
                    <div className="flex-1 overflow-hidden">
                        <p className="font-black text-sm text-slate-800 truncate leading-none mb-1 uppercase tracking-tight">{item.name || (item.status === 'SUCCESS' ? 'Người dùng' : 'Người lạ')}</p>
                        <p className="text-[9px] font-bold text-slate-400 uppercase tracking-widest truncate">
                          {item.timestamp 
                              ? new Date(item.timestamp.replace(' ', 'T') + 'Z').toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) 
                              : new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})} 
                          {item.employee_id && ` • ID: ${item.employee_id}`}
                        </p>
                    </div>
                    <div className={`text-[10px] font-black px-2 py-1 rounded-lg border whitespace-nowrap ${
                        item.status === 'SUCCESS' ? 'bg-emerald-50 text-emerald-600 border-emerald-100' : 
                        item.status === 'SPAM' ? 'bg-amber-50 text-amber-600 border-amber-100' : 
                        'bg-rose-50 text-rose-600 border-rose-100'
                    }`}>
                        {item.status === 'SUCCESS' ? formatScore(item.score) : item.status}
                    </div>
                  </div>
                  {item.status !== 'SUCCESS' && item.reason && (
                    <p className="text-[8px] font-bold text-slate-400 italic ml-14 truncate">"{item.reason}"</p>
                  )}
                </div>
              ))
            )}
         </div>
      </div>

      {/* Security Tip Bento */}
      <div className="bento-card p-6 bg-slate-900 border-none text-white shadow-2xl">
         <div className="flex gap-4">
            <div className="bg-blue-600 p-2.5 rounded-2xl text-white shadow-xl shadow-blue-500/20 h-fit">
               <Zap size={18} />
            </div>
            <div>
               <p className="text-blue-400 font-black text-[10px] uppercase tracking-widest mb-1">Mẹo bảo mật</p>
               <p className="text-slate-400 text-[11px] font-medium leading-relaxed">
                  Đảm bảo không che khuất các điểm đặc trưng trên khuôn mặt.
               </p>
            </div>
         </div>
      </div>

    </div>
  );
}