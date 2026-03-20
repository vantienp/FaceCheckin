import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

/**
 * Utility to convert a File object to a Base64 string
 */
const fileToBase64 = (file: File): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => resolve(reader.result as string);
    reader.onerror = error => reject(error);
  });
};

export const checkinService = {
  processFile: async (file: File) => {
    const base64 = await fileToBase64(file);
    const response = await apiClient.post('/checkin/process', {
      image_base64: base64,
    });
    return response.data;
  },
};

export const enrollmentService = {
  batchFile: async (employeeId: string, name: string, files: File[], department?: string) => {
    const base64Files = await Promise.all(files.map(f => fileToBase64(f)));
    const response = await apiClient.post('/enroll/batch', {
      employee_id: employeeId,
      name: name,
      department: department,
      images_base64: base64Files,
    });
    return response.data;
  },
};

export default apiClient;
