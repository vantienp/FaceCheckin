import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

/**
 * Utility to convert a File object to a Base64 string
 */
export const fileToBase64 = (file: File | Blob): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.readAsDataURL(file);
    reader.onload = () => {
      if (typeof reader.result === 'string') {
        const base64 = reader.result.split(',')[1];
        resolve(base64);
      } else {
        reject(new Error("Failed to convert file to base64"));
      }
    };
    reader.onerror = error => reject(error);
  });
};

export const checkinService = {
  processFile: async (file: File | Blob) => {
    const base64 = await fileToBase64(file);
    const response = await apiClient.post('/checkin/process', {
      image_base64: base64,
    });
    return response.data;
  },
};

export const enrollmentService = {
  batchFile: async (employeeId: string, name: string, files: (File | Blob)[], department?: string) => {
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

export const adminService = {
  getEmployees: async () => {
    const response = await apiClient.get('/admin/employees');
    return response.data;
  },
  updateEmployee: async (employeeId: string, name?: string, department?: string) => {
    const response = await apiClient.put(`/admin/employees/${employeeId}`, null, {
      params: { name, department }
    });
    return response.data;
  },
  deleteEmployee: async (employeeId: string) => {
    const response = await apiClient.delete(`/admin/employees/${employeeId}`);
    return response.data;
  },
  reenrollEmployee: async (employeeId: string, name: string, files: (File | Blob)[], department?: string) => {
    const base64Files = await Promise.all(files.map(f => fileToBase64(f)));
    const response = await apiClient.post(`/admin/employees/${employeeId}/reenroll`, {
      employee_id: employeeId,
      name: name,
      department: department,
      images_base64: base64Files,
    });
    return response.data;
  },
  getLogs: async (params: { limit?: number, offset?: number, type?: string, employee_id?: string, from_date?: string, to_date?: string } = {}) => {
    const response = await apiClient.get('/admin/logs', { params });
    return response.data;
  },
};

export const systemService = {
  getHealth: async () => {
    const response = await apiClient.get('/system/health');
    return response.data;
  },
  getConfig: async () => {
    const response = await apiClient.get('/system/config');
    return response.data;
  },
  updateConfig: async (newConfig: any) => {
    const response = await apiClient.put('/system/config', newConfig);
    return response.data;
  },
  getStats: async () => {
    const response = await apiClient.get('/system/stats');
    return response.data;
  },
};

export default apiClient;
