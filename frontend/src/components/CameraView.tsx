import { useRef, useState, useCallback, useImperativeHandle, forwardRef } from 'react';
import Webcam from 'react-webcam';
import { RefreshCcw, Camera } from 'lucide-react';

interface CameraViewProps {
  onCapture: (file: File) => void;
  isProcessing?: boolean;
}

export interface CameraViewRef {
  capture: () => void;
}

const dataURLtoFile = (dataurl: string, filename: string): File => {
  const arr = dataurl.split(',');
  const mimeMatch = arr[0].match(/:(.*?);/);
  const mime = mimeMatch ? mimeMatch[1] : 'image/jpeg';
  const bstr = atob(arr[1]);
  let n = bstr.length;
  const u8arr = new Uint8Array(n);
  while (n--) {
    u8arr[n] = bstr.charCodeAt(n);
  }
  return new File([u8arr], filename, { type: mime });
};

const CameraView = forwardRef<CameraViewRef, CameraViewProps>(({ onCapture, isProcessing = false }, ref) => {
  const webcamRef = useRef<Webcam>(null);
  const [facingMode, setFacingMode] = useState<'user' | 'environment'>('user');

  const capture = useCallback(() => {
    if (isProcessing) return;
    
    console.log("Triggering capture...");
    const imageSrc = webcamRef.current?.getScreenshot();
    
    if (!imageSrc) {
      console.error("Failed to get screenshot from webcam. Stream might not be ready.");
      alert("Máy ảnh chưa sẵn sàng, vui lòng đợi giây lát.");
      return;
    }

    const img = new Image();
    img.onload = () => {
      console.log("Image loaded for processing...");
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      if (!ctx) {
        console.error("Failed to get canvas context");
        return;
      }

      // Target size for direct crop (no scaling)
      const targetWidth = 640;
      const targetHeight = 640;

      canvas.width = targetWidth;
      canvas.height = targetHeight;

      // Direct center crop logic: no scaling, just a 640x640 cutout
      // Assuming source is 1280x720, sx = (1280-640)/2 = 320, sy = (720-640)/2 = 40
      const sx = (img.width - targetWidth) / 2;
      const sy = (img.height - targetHeight) / 2;

      // Draw the 640x640 cropped area directly onto the 640x640 canvas (1:1 mapping)
      ctx.drawImage(
        img,
        sx, sy, targetWidth, targetHeight,
        0, 0, targetWidth, targetHeight
      );

      // Export with 85% JPEG quality
      const croppedDataUrl = canvas.toDataURL('image/jpeg', 0.85);
      const file = dataURLtoFile(croppedDataUrl, `capture_${Date.now()}.jpg`);
      console.log("Image processed, calling onCapture callback...");
      onCapture(file);
    };
    
    img.onerror = () => {
      console.error("Failed to load screenshot image object.");
    };
    
    img.src = imageSrc;
  }, [webcamRef, onCapture, isProcessing]);

  useImperativeHandle(ref, () => ({
    capture
  }));

  const toggleCamera = () => {
    setFacingMode(prev => (prev === 'user' ? 'environment' : 'user'));
  };

  return (
    <div className="flex flex-col items-center gap-6 w-full h-full justify-center">
      <div className="relative rounded-[3rem] overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.3)] bg-slate-900 border-[6px] border-white ring-1 ring-slate-200 group w-full aspect-video md:aspect-auto">
        <Webcam
          audio={false}
          ref={webcamRef}
          mirrored={true}
          screenshotFormat="image/jpeg"
          forceScreenshotSourceSize={true}
          videoConstraints={{
            facingMode,
            width: 1280,
            height: 720,
          }}
          className="w-full h-full object-cover brightness-110 contrast-105"
        />
        
        {/* Pro Max Overlay */}
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <div className="absolute inset-0 bg-gradient-to-t from-slate-900/40 via-transparent to-slate-900/40" />

          <div className="w-[45%] h-[70%] border-2 border-white/30 rounded-[4rem] relative shadow-[0_0_0_2000px_rgba(15,23,42,0.5)]">
             <div className="absolute -top-1 -left-1 w-12 h-12 border-t-[6px] border-l-[6px] border-blue-500 rounded-tl-[3rem]" />
             <div className="absolute -top-1 -right-1 w-12 h-12 border-t-[6px] border-r-[6px] border-blue-500 rounded-tr-[3rem]" />
             <div className="absolute -bottom-1 -left-1 w-12 h-12 border-b-[6px] border-l-[6px] border-blue-500 rounded-bl-[3rem]" />
             <div className="absolute -bottom-1 -right-1 w-12 h-12 border-b-[6px] border-r-[6px] border-blue-500 rounded-br-[3rem]" />
             
             {isProcessing && (
               <div className="absolute left-6 right-6 h-1.5 bg-gradient-to-r from-transparent via-blue-400 to-transparent shadow-[0_0_20px_rgba(59,130,246,1)] rounded-full animate-scan z-20" />
             )}

             <div className="absolute -bottom-16 left-1/2 -translate-x-1/2 whitespace-nowrap bg-blue-600 text-white px-6 py-2 rounded-2xl text-[11px] font-black uppercase tracking-[0.2em] shadow-2xl border border-white/20">
                {isProcessing ? 'ĐANG XÁC THỰC SINH TRẮC...' : 'VUI LÒNG GIỮ NGUYÊN VỊ TRÍ'}
             </div>
          </div>
        </div>

        {isProcessing && (
          <div className="absolute inset-0 bg-slate-900/30 backdrop-blur-[3px] flex items-center justify-center z-30">
             <div className="w-20 h-20 border-[6px] border-blue-500/20 border-t-blue-500 rounded-full animate-spin shadow-blue-500/50" />
          </div>
        )}
      </div>

      <div className="flex items-center gap-6 mt-2">
        <button
          onClick={capture}
          disabled={isProcessing}
          className="flex items-center justify-center gap-4 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 disabled:from-slate-400 disabled:to-slate-500 text-white rounded-[2rem] px-12 py-6 font-black text-sm uppercase tracking-[0.2em] transition-all shadow-2xl shadow-blue-200 active:scale-95 group"
        >
          <Camera size={28} className="group-hover:rotate-12 transition-transform" />
          <span>CHỤP ẢNH XÁC THỰC</span>
        </button>

        <button
          onClick={toggleCamera}
          className="flex items-center justify-center p-6 rounded-[2rem] bg-white border border-slate-200 hover:bg-slate-50 text-slate-600 transition-all shadow-xl active:scale-90"
          title="Đổi Camera"
        >
          <RefreshCcw size={24} />
        </button>
      </div>
    </div>
  );
});

CameraView.displayName = 'CameraView';
export default CameraView;