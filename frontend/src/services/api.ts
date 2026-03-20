import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

export const checkinService = {
  processFile: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await apiClient.post('/checkin/process-file', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};

export const enrollmentService = {
  batchFile: async (employeeId: string, name: string, files: File[], department?: string) => {
    const formData = new FormData();
    formData.append('employee_id', employeeId);
    formData.append('name', name);
    if (department) {
      formData.append('department', department);
    }
    files.forEach((file) => {
      formData.append('files', file);
    });
    const response = await apiClient.post('/enroll/batch-file', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};

export default apiClient;
