import { useState } from 'react';
import { enrollmentService } from '../services/api';
import { 
  CheckCircle2, 
  UserPlus, 
  Fingerprint,
  Loader2,
  AlertCircle,
  ChevronLeft,
  Info
} from 'lucide-react';

const POSES = [
  { id: 'front', label: 'Chính diện', desc: 'Nhìn thẳng' },
  { id: 'down', label: 'Cúi xuống', desc: 'Hơi cúi đầu' },
  { id: 'up', label: 'Ngẩng lên', desc: 'Hơi ngửa đầu' },
  { id: 'left', label: 'Quay trái', desc: 'Xoay sang trái' },
  { id: 'right', label: 'Quay phải', desc: 'Xoay sang phải' },
];

interface EnrollmentPanelProps {
  files: (File | null)[];
  onCapture: () => void;
  onReset: () => void;
  onStart: () => void;
  isCapturing: boolean;
}

export default function EnrollmentPanel({ files, onCapture, onReset, onStart, isCapturing }: EnrollmentPanelProps) {
  const [isModeActive, setIsModeActive] = useState(false);
  const [step, setStep] = useState(0); 
  const [employeeId, setEmployeeId] = useState('');
  const [name, setName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const handleStart = () => {
    onReset();
    onStart();
    setStep(0);
    setIsModeActive(true);
    setSuccess(false);
    setError(null);
  };

  const handleCaptureClick = () => {
    onCapture();
    if (step < 4) {
      setTimeout(() => setStep(step + 1), 600);
    } else {
      setStep(5); // Chuyển sang bước nhập thông tin
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!employeeId || !name) {
      setError('Vui lòng nhập ID và Tên');
      return;
    }

    const validFiles = files.filter((f): f is File => f !== null);
    if (validFiles.length < 5) {
      setError('Cần đủ 5 ảnh tư thế');
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const res = await enrollmentService.batchFile(employeeId, name, validFiles);
      if (res.status === 'SUCCESS') {
        setSuccess(true);
        setIsModeActive(false);
        onReset(); // Switch back to check-in mode in App.tsx
      } else {
        setError(res.reason || 'Lỗi đăng ký');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Lỗi server');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    setIsModeActive(false);
    onReset();
    setSuccess(false);
  };

  if (success) {
    return (
      <div className="bento-card p-8 flex flex-col items-center justify-center text-center h-full bg-emerald-50/30 ring-4 ring-emerald-500/20">
         <div className="w-20 h-20 bg-emerald-500 rounded-3xl flex items-center justify-center mb-6 shadow-lg shadow-emerald-200 animate-bounce">
            <CheckCircle2 size={40} className="text-white" />
         </div>
         <h2 className="text-2xl font-black text-slate-900 mb-2 uppercase">Thành công!</h2>
         <p className="text-slate-500 text-sm mb-8">Dữ liệu của <b>{name}</b> đã được số hóa.</p>
         <button onClick={handleStart} className="w-full py-4 rounded-2xl bg-slate-900 text-white font-black text-xs uppercase tracking-widest hover:bg-slate-800 transition-all">
            Đăng ký thêm
         </button>
      </div>
    );
  }

  if (!isModeActive) {
    return (
      <div className="bento-card p-10 flex flex-col items-center justify-center text-center h-full group bg-gradient-to-b from-white to-slate-50">
         <div className="w-24 h-24 bg-blue-50 rounded-[2.5rem] flex items-center justify-center mb-8 group-hover:scale-110 transition-transform duration-500 shadow-xl shadow-blue-100">
            <UserPlus size={40} className="text-blue-600" />
         </div>
         <h2 className="text-2xl font-black text-slate-900 mb-4 tracking-tight uppercase">Đăng ký mới</h2>
         <p className="text-slate-400 text-sm font-medium mb-10 leading-relaxed">Thêm nhân viên mới vào mạng lưới định danh sinh trắc học.</p>
         <button 
            onClick={handleStart}
            className="w-full py-5 rounded-2xl bg-blue-600 text-white font-black text-xs uppercase tracking-widest hover:bg-blue-700 shadow-2xl shadow-blue-200 transition-all active:scale-95"
         >
            Bắt đầu thủ tục
         </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6 h-full overflow-hidden animate-in slide-in-from-left duration-500">
       
       {/* Steps Progress Bento */}
       <div className="bento-card p-8 bg-gradient-to-br from-indigo-600 to-blue-700 text-white border-none shadow-2xl shadow-blue-200">
          <div className="flex items-center gap-3 mb-8 opacity-60">
             <Fingerprint size={18} />
             <span className="text-[10px] font-black uppercase tracking-[0.2em]">Tiến trình đăng ký</span>
          </div>

          <div className="space-y-5">
             {POSES.map((pose, idx) => (
               <div key={idx} className={`flex items-center gap-4 transition-all duration-500 ${idx === step ? 'translate-x-2' : 'opacity-30'}`}>
                  <div className={`w-8 h-8 rounded-xl flex items-center justify-center font-black text-[10px] ${idx < step ? 'bg-emerald-400 text-slate-900' : idx === step ? 'bg-white text-blue-700 ring-4 ring-white/20' : 'bg-white/10 text-white'}`}>
                     {idx < step ? <CheckCircle2 size={14} /> : idx + 1}
                  </div>
                  <div className="flex-1">
                     <p className={`text-[11px] font-black uppercase tracking-widest ${idx === step ? 'text-white' : 'text-blue-100'}`}>{pose.label}</p>
                     {idx === step && <p className="text-[10px] font-medium text-blue-200 leading-none mt-1">{pose.desc}</p>}
                  </div>
               </div>
             ))}
             <div className={`flex items-center gap-4 transition-all duration-500 ${step === 5 ? 'translate-x-2' : 'opacity-30'}`}>
                <div className={`w-8 h-8 rounded-xl flex items-center justify-center font-black text-[10px] ${step === 5 ? 'bg-white text-blue-700 ring-4 ring-white/20' : 'bg-white/10 text-white'}`}>6</div>
                <p className={`text-[11px] font-black uppercase tracking-widest ${step === 5 ? 'text-white' : 'text-blue-100'}`}>Hoàn tất</p>
             </div>
          </div>
       </div>

       {/* Form / Actions Bento */}
       <div className="bento-card p-8 flex-1 flex flex-col">
          <div className="space-y-6 flex-1 overflow-y-auto pr-2 custom-scrollbar">
             {step < 5 ? (
               <div className="space-y-6">
                  <div className="bg-blue-50 p-4 rounded-2xl border border-blue-100 flex gap-3">
                     <Info size={16} className="text-blue-600 shrink-0" />
                     <p className="text-[11px] font-medium text-blue-800 leading-relaxed">Vui lòng căn chỉnh khuôn mặt vào khung và nhấn <b>Chụp</b> cho từng tư thế.</p>
                  </div>
                  
                  <div>
                    <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-4 ml-1">Dữ liệu ({files.filter(f => f !== null).length}/5)</p>
                    <div className="grid grid-cols-5 gap-2">
                       {files.map((file, idx) => (
                         <div key={idx} className={`aspect-square rounded-xl border-2 overflow-hidden transition-all ${idx === step ? 'border-blue-500 ring-2 ring-blue-50' : file ? 'border-emerald-500 bg-emerald-50' : 'border-slate-100 bg-slate-50'}`}>
                            {file && <img src={URL.createObjectURL(file)} className="w-full h-full object-cover" alt="pose" />}
                         </div>
                       ))}
                    </div>
                  </div>
               </div>
             ) : (
               <div className="space-y-6 animate-in zoom-in duration-300">
                  <div className="space-y-2">
                    <label className="text-[9px] font-black text-slate-400 uppercase tracking-widest ml-1">Mã nhân viên</label>
                    <input type="text" value={employeeId} onChange={e => setEmployeeId(e.target.value)} placeholder="EMP-XXX" className="w-full px-5 py-3.5 rounded-2xl bg-slate-50 border-2 border-transparent focus:border-blue-500 focus:bg-white outline-none transition-all font-bold text-sm text-slate-800" />
                  </div>
                  <div className="space-y-2">
                    <label className="text-[9px] font-black text-slate-400 uppercase tracking-widest ml-1">Họ và tên</label>
                    <input type="text" value={name} onChange={e => setName(e.target.value)} placeholder="NGUYEN VAN A" className="w-full px-5 py-3.5 rounded-2xl bg-slate-50 border-2 border-transparent focus:border-blue-500 focus:bg-white outline-none transition-all font-bold text-sm text-slate-800" />
                  </div>
                  {error && (
                    <div className="bg-rose-50 border border-rose-100 text-rose-600 p-4 rounded-2xl flex gap-3 items-center animate-shake">
                       <AlertCircle size={16} className="shrink-0" />
                       <p className="text-[10px] font-bold italic">"{error}"</p>
                    </div>
                  )}
               </div>
             )}
          </div>

          <div className="flex flex-col gap-3 mt-8 shrink-0">
             {step < 5 ? (
               <button 
                  onClick={handleCaptureClick}
                  disabled={isCapturing}
                  className="w-full py-4 rounded-2xl bg-emerald-500 text-white font-black text-xs uppercase tracking-widest hover:bg-emerald-600 shadow-xl shadow-emerald-100 transition-all active:scale-95 flex justify-center items-center gap-2"
               >
                  {isCapturing ? <Loader2 className="animate-spin" size={16} /> : <><Fingerprint size={16} /> <span>Chụp tư thế</span></>}
               </button>
             ) : (
               <button 
                  onClick={handleSubmit}
                  disabled={loading}
                  className="w-full py-4 rounded-2xl bg-blue-600 text-white font-black text-xs uppercase tracking-widest hover:bg-blue-700 shadow-xl shadow-blue-200 transition-all active:scale-95 flex justify-center items-center gap-2"
               >
                  {loading ? <Loader2 className="animate-spin" size={16} /> : <><CheckCircle2 size={16} /> <span>Xác nhận dữ liệu</span></>}
               </button>
             )}
             
             <div className="flex gap-2">
                {step > 0 && (
                  <button onClick={() => setStep(step - 1)} className="flex-1 py-3 rounded-xl bg-slate-100 text-slate-400 font-black text-[10px] uppercase tracking-widest hover:bg-slate-200 transition-all flex items-center justify-center gap-1">
                    <ChevronLeft size={14} /> Quay lại
                  </button>
                )}
                <button onClick={handleCancel} className="flex-1 py-3 rounded-xl bg-slate-100 text-slate-400 font-black text-[10px] uppercase tracking-widest hover:bg-rose-50 hover:text-rose-400 transition-all">
                   Hủy bỏ
                </button>
             </div>
          </div>
       </div>

    </div>
  );
}