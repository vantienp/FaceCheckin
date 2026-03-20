import { useState, useCallback } from 'react';
import CameraView from './CameraView';
import { enrollmentService } from '../services/api';
import { 
  Loader2, 
  CheckCircle2, 
  ChevronRight, 
  ChevronLeft, 
  UserPlus, 
  AlertCircle
} from 'lucide-react';

const POSES = [
  { id: 'front', label: 'Chính diện', desc: 'Nhìn thẳng vào camera' },
  { id: 'down', label: 'Cúi xuống', desc: 'Hơi cúi đầu xuống một chút' },
  { id: 'up', label: 'Ngẩng lên', desc: 'Hơi ngửa đầu lên trên' },
  { id: 'left', label: 'Quay trái', desc: 'Xoay mặt sang phía bên trái' },
  { id: 'right', label: 'Quay phải', desc: 'Xoay mặt sang phía bên phải' },
];

export default function EnrollmentWizard() {
  const [step, setStep] = useState(0); // 0-4: Poses, 5: Info Form, 6: Success/Result
  const [files, setFiles] = useState<(File | null)[]>([null, null, null, null, null]);
  const [employeeId, setEmployeeId] = useState('');
  const [name, setName] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCapture = useCallback((file: File) => {
    const newFiles = [...files];
    newFiles[step] = file;
    setFiles(newFiles);
    
    if (step < 4) {
      setTimeout(() => setStep(step + 1), 600);
    } else {
      setTimeout(() => setStep(5), 600);
    }
  }, [files, step]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!employeeId || !name) {
      setError('Vui lòng nhập đầy đủ ID và Tên');
      return;
    }

    const finalFiles = files.filter((f): f is File => f !== null);
    if (finalFiles.length < 5) {
      setError('Vui lòng chụp đủ 5 tư thế');
      setStep(0);
      return;
    }

    setLoading(true);
    setError(null);
    try {
      await enrollmentService.batchFile(employeeId, name, finalFiles);
      setStep(6);
    } catch (err: any) {
      console.error('Enrollment error:', err);
      setError(err.response?.data?.detail || 'Lỗi đăng ký. Vui lòng thử lại.');
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setStep(0);
    setFiles([null, null, null, null, null]);
    setEmployeeId('');
    setName('');
    setError(null);
  };

  // UI cho từng bước Pose
  if (step <= 4) {
    return (
      <div className="w-full max-w-7xl animate-in fade-in slide-in-from-bottom-6 duration-700">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-stretch">
          
          {/* Main: Camera Bento */}
          <div className="lg:col-span-8">
            <div className="bento-card p-6 h-full flex flex-col items-center justify-center relative overflow-hidden group">
               <div className="absolute top-8 left-8 flex items-center gap-3 z-10">
                  <div className="bg-blue-600 px-4 py-1.5 rounded-full shadow-lg shadow-blue-200">
                     <p className="text-[10px] font-black text-white uppercase tracking-[0.2em]">Tư thế {step + 1}/5</p>
                  </div>
               </div>
               <CameraView onCapture={handleCapture} />
            </div>
          </div>

          {/* Sidebar: Poses & Progress */}
          <div className="lg:col-span-4 flex flex-col gap-6">
            
            {/* Guide Card */}
            <div className="bento-card p-8 bg-gradient-to-br from-blue-700 to-indigo-800 text-white border-none">
               <p className="text-[10px] font-black uppercase tracking-[0.3em] opacity-60 mb-4">Hướng dẫn đăng ký</p>
               <h2 className="text-3xl font-black tracking-tight mb-2 italic">"{POSES[step].label}"</h2>
               <p className="text-blue-100 font-medium text-sm leading-relaxed mb-8">{POSES[step].desc}</p>
               
               <div className="space-y-4">
                  {POSES.map((pose, idx) => (
                    <div key={idx} className={`flex items-center gap-4 transition-all duration-500 ${idx === step ? 'translate-x-2' : 'opacity-40'}`}>
                       <div className={`w-8 h-8 rounded-xl flex items-center justify-center font-black text-xs ${idx < step ? 'bg-emerald-400 text-slate-900' : idx === step ? 'bg-white text-blue-700 ring-4 ring-white/20' : 'bg-white/10 text-white'}`}>
                          {idx < step ? <CheckCircle2 size={16} /> : idx + 1}
                       </div>
                       <p className={`text-sm font-black uppercase tracking-widest ${idx === step ? 'text-white' : 'text-blue-200'}`}>{pose.label}</p>
                    </div>
                  ))}
               </div>
            </div>

            {/* Collected Images Bento */}
            <div className="bento-card p-6 flex-1">
               <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-4">Dữ liệu đã thu thập</p>
               <div className="grid grid-cols-5 gap-2">
                  {files.map((file, idx) => (
                    <div key={idx} className={`aspect-square rounded-2xl border-2 overflow-hidden transition-all duration-300 ${idx === step ? 'border-blue-500 ring-4 ring-blue-50' : file ? 'border-emerald-500' : 'border-slate-100 bg-slate-50 opacity-40'}`}>
                       {file ? (
                         <img src={URL.createObjectURL(file)} className="w-full h-full object-cover" alt="pose" />
                       ) : (
                         <div className="flex items-center justify-center h-full text-[10px] font-black text-slate-300">{idx + 1}</div>
                       )}
                    </div>
                  ))}
               </div>
               
               <div className="mt-8 flex justify-between items-center">
                  <button onClick={() => setStep(step - 1)} disabled={step === 0} className="p-3 rounded-2xl bg-slate-100 text-slate-400 hover:bg-slate-200 disabled:opacity-20 transition-all">
                     <ChevronLeft size={20} />
                  </button>
                  <div className="flex gap-1">
                     {POSES.map((_, idx) => (
                       <div key={idx} className={`h-1 rounded-full transition-all ${idx === step ? 'w-6 bg-blue-600' : 'w-2 bg-slate-200'}`} />
                     ))}
                  </div>
                  {files[step] && (
                    <button onClick={() => setStep(step + 1)} className="p-3 rounded-2xl bg-blue-600 text-white shadow-lg shadow-blue-100 hover:bg-blue-700 transition-all">
                       <ChevronRight size={20} />
                    </button>
                  )}
               </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Bước nhập thông tin
  if (step === 5) {
    return (
      <div className="w-full max-w-2xl animate-in zoom-in fade-in duration-500">
        <div className="bento-card p-12 overflow-hidden relative">
           <div className="absolute top-0 right-0 w-64 h-64 bg-blue-50 rounded-bl-full -mr-20 -mt-20 opacity-50" />
           
           <div className="flex flex-col items-center mb-12 relative z-10">
              <div className="bg-blue-600 p-6 rounded-[2rem] text-white shadow-2xl shadow-blue-200 mb-6 animate-float">
                 <UserPlus size={40} />
              </div>
              <h2 className="text-4xl font-black text-slate-900 tracking-tight mb-2">Thông tin định danh</h2>
              <p className="text-slate-400 font-medium">Hoàn tất quá trình số hóa dữ liệu nhân sự</p>
           </div>

           <form onSubmit={handleSubmit} className="space-y-8 relative z-10 max-w-md mx-auto">
              <div className="space-y-3">
                 <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Mã nhân viên (ID)</label>
                 <input 
                    type="text" 
                    value={employeeId} 
                    onChange={e => setEmployeeId(e.target.value)} 
                    placeholder="MEB-2026-XXX"
                    className="w-full px-6 py-4 rounded-2xl bg-slate-50 border-2 border-transparent focus:border-blue-500 focus:bg-white outline-none transition-all font-bold text-slate-800"
                    required 
                 />
              </div>

              <div className="space-y-3">
                 <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Họ và tên nhân viên</label>
                 <input 
                    type="text" 
                    value={name} 
                    onChange={e => setName(e.target.value)} 
                    placeholder="NGUYEN VAN AN"
                    className="w-full px-6 py-4 rounded-2xl bg-slate-50 border-2 border-transparent focus:border-blue-500 focus:bg-white outline-none transition-all font-bold text-slate-800"
                    required 
                 />
              </div>

              {error && (
                <div className="bg-rose-50 border border-rose-100 text-rose-600 p-5 rounded-2xl flex gap-4 items-center animate-in shake">
                   <AlertCircle size={20} className="shrink-0" />
                   <p className="text-sm font-bold italic">"{error}"</p>
                </div>
              )}

              <div className="flex gap-4 pt-4">
                 <button type="button" onClick={() => setStep(4)} className="flex-1 py-5 rounded-2xl font-black text-xs uppercase tracking-widest text-slate-400 bg-slate-100 hover:bg-slate-200 transition-all">Quay lại</button>
                 <button type="submit" disabled={loading} className="flex-[2] py-5 rounded-2xl font-black text-xs uppercase tracking-widest text-white bg-blue-600 hover:bg-blue-700 shadow-2xl shadow-blue-200 transition-all active:scale-95 flex justify-center items-center gap-3">
                    {loading ? <Loader2 className="animate-spin" size={20} /> : <><span>Xác nhận đăng ký</span> <ChevronRight size={18} /></>}
                 </button>
              </div>
           </form>
        </div>
      </div>
    );
  }

  // Thành công
  return (
    <div className="w-full max-w-2xl animate-in zoom-in fade-in duration-700">
       <div className="bento-card p-16 text-center overflow-hidden relative">
          <div className="absolute inset-0 bg-gradient-to-b from-blue-50/50 to-transparent pointer-events-none" />
          
          <div className="w-32 h-32 bg-emerald-500 rounded-[2.5rem] flex items-center justify-center mx-auto mb-10 shadow-2xl shadow-emerald-200 relative">
             <div className="absolute inset-0 bg-emerald-400 rounded-[2.5rem] animate-ping opacity-20" />
             <CheckCircle2 className="text-white relative z-10" size={64} />
          </div>

          <h2 className="text-4xl font-black text-slate-900 uppercase tracking-tight mb-4">Đã số hóa thành công!</h2>
          <p className="text-slate-500 font-medium mb-12 max-w-sm mx-auto">Dữ liệu khuôn mặt của <span className="text-slate-900 font-black">{name}</span> đã được tích hợp vào mạng lưới nhận diện.</p>

          <div className="bg-slate-50 p-8 rounded-[2.5rem] border border-slate-100 text-left mb-12 relative group">
             <div className="absolute top-4 right-4 opacity-5 group-hover:opacity-10 transition-opacity">
                <UserPlus size={80} />
             </div>
             <div className="space-y-4">
                <div className="flex justify-between items-center py-2 border-b border-slate-200 border-dashed">
                   <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Nhân viên</span>
                   <span className="font-black text-slate-900 text-xl">{name}</span>
                </div>
                <div className="flex justify-between items-center py-2">
                   <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Mã định danh</span>
                   <span className="font-black text-slate-500 italic">#{employeeId}</span>
                </div>
             </div>
          </div>

          <button onClick={reset} className="w-full py-6 rounded-2xl bg-slate-900 text-white font-black text-xs uppercase tracking-[0.3em] hover:bg-slate-800 shadow-2xl transition-all active:scale-95">
             ĐĂNG KÝ NGƯỜI TIẾP THEO
          </button>
       </div>
    </div>
  );
}