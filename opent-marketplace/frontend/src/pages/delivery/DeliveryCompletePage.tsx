import React, { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Button } from '../../components/common/Button';
import { Input } from '../../components/common/Input';
import { Camera, CheckCircle, MapPin } from 'lucide-react';

export const DeliveryCompletePage: React.FC = () => {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [otp, setOtp] = useState('');
  const [photo, setPhoto] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isComplete, setIsComplete] = useState(false);

  const handlePhotoCapture = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setPhoto(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSubmit = async () => {
    if (otp.length !== 4) return;
    
    setIsSubmitting(true);
    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 1500));
    setIsSubmitting(false);
    setIsComplete(true);
    
    // Redirect after showing success
    setTimeout(() => {
      navigate('/delivery');
    }, 2000);
  };

  if (isComplete) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center p-4">
        <div className="text-center">
          <div className="w-24 h-24 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-6 animate-bounce">
            <CheckCircle className="w-12 h-12 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Delivery Complete!</h1>
          <p className="text-gray-600">Great job! Order delivered successfully.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-lg mx-auto px-4 py-4">
          <h1 className="text-xl font-bold text-gray-900">Complete Delivery</h1>
          <p className="text-sm text-gray-500">Order #{id}</p>
        </div>
      </header>

      <main className="max-w-lg mx-auto px-4 py-6">
        {/* Customer Info */}
        <div className="bg-white rounded-xl p-4 shadow-sm mb-4">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center flex-shrink-0">
              <MapPin className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <p className="font-medium text-gray-900">Rahul Sharma</p>
              <p className="text-sm text-gray-500">123 Main Street, Koramangala, Bangalore</p>
            </div>
          </div>
        </div>

        {/* OTP Input */}
        <div className="bg-white rounded-xl p-6 shadow-sm mb-4">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Enter Delivery OTP</h2>
          <p className="text-sm text-gray-500 mb-4">
            Ask the customer for the 4-digit OTP shown in their app
          </p>
          
          <div className="flex justify-center gap-3 mb-4">
            {[0, 1, 2, 3].map((index) => (
              <input
                key={index}
                type="text"
                maxLength={1}
                value={otp[index] || ''}
                onChange={(e) => {
                  const value = e.target.value.replace(/\D/g, '');
                  if (value) {
                    const newOtp = otp.split('');
                    newOtp[index] = value[0];
                    setOtp(newOtp.join(''));
                    // Focus next input
                    const nextInput = e.target.parentElement?.nextElementSibling?.querySelector('input');
                    if (nextInput) nextInput.focus();
                  }
                }}
                onKeyDown={(e) => {
                  if (e.key === 'Backspace' && !otp[index] && index > 0) {
                    const prevInput = e.currentTarget.parentElement?.previousElementSibling?.querySelector('input');
                    if (prevInput) prevInput.focus();
                  }
                }}
                className="w-14 h-16 text-center text-2xl font-bold border-2 border-gray-200 rounded-xl focus:border-green-500 focus:outline-none transition-colors"
              />
            ))}
          </div>
        </div>

        {/* Photo Capture */}
        <div className="bg-white rounded-xl p-6 shadow-sm mb-4">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Delivery Photo (Optional)</h2>
          
          {photo ? (
            <div className="relative">
              <img src={photo} alt="Delivery" className="w-full h-48 object-cover rounded-lg" />
              <button
                onClick={() => setPhoto(null)}
                className="absolute top-2 right-2 bg-red-500 text-white p-2 rounded-full"
              >
                ×
              </button>
            </div>
          ) : (
            <label className="flex flex-col items-center justify-center w-full h-48 border-2 border-dashed border-gray-300 rounded-lg cursor-pointer hover:border-green-500 transition-colors">
              <Camera className="w-12 h-12 text-gray-400 mb-2" />
              <span className="text-sm text-gray-500">Take a photo of delivered items</span>
              <input
                type="file"
                accept="image/*"
                capture="environment"
                onChange={handlePhotoCapture}
                className="hidden"
              />
            </label>
          )}
        </div>

        {/* Submit Button */}
        <Button
          className="w-full"
          size="lg"
          disabled={otp.length !== 4 || isSubmitting}
          isLoading={isSubmitting}
          onClick={handleSubmit}
        >
          Complete Delivery
        </Button>
      </main>
    </div>
  );
};
