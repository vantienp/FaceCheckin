import React, { useState, useEffect } from "react";
import { adminService, systemService } from "../services/api";
import {
  Users,
  History,
  Settings,
  Trash2,
  RefreshCcw,
  Activity,
  Database,
  Shield,
  AlertTriangle,
  CheckCircle,
} from "lucide-react";

const SettingsView: React.FC = () => {
  const [activeTab, setActiveTab] = useState<"users" | "logs" | "system">(
    "logs",
  );
  const [employees, setEmployees] = useState<any[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [config, setConfig] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [filterType, setFilterType] = useState("");

  useEffect(() => {
    fetchData();
  }, [activeTab, filterType]);

  const fetchData = async () => {
    setLoading(true);
    try {
      if (activeTab === "users") {
        const data = await adminService.getEmployees();
        setEmployees(data);
      } else if (activeTab === "logs") {
        const data = await adminService.getLogs({
          type: filterType || undefined,
        });
        setLogs(data);
      } else if (activeTab === "system") {
        const [configData, healthData, statsData] = await Promise.all([
          systemService.getConfig(),
          systemService.getHealth(),
          systemService.getStats(),
        ]);
        setConfig(configData);
        setHealth(healthData);
        setStats(statsData);
      }
    } catch (error) {
      console.error("Error fetching data:", error);
    }
    setLoading(false);
  };

  const handleDeleteUser = async (id: string) => {
    if (window.confirm(`Are you sure you want to delete employee ${id}?`)) {
      try {
        await adminService.deleteEmployee(id);
        fetchData();
      } catch (error) {
        alert("Failed to delete employee");
      }
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "SUCCESS":
        return "text-green-500";
      case "FAILED":
        return "text-red-500";
      case "SPAM":
        return "text-yellow-500";
      case "UNRECOGNIZED":
        return "text-orange-500";
      default:
        return "text-gray-500";
    }
  };

  return (
    <div className="flex flex-col h-full bg-white rounded-3xl shadow-xl overflow-hidden border border-gray-100">
      {/* Tab Header */}
      <div className="flex border-b border-gray-100">
        <button
          onClick={() => setActiveTab("logs")}
          className={`flex-1 py-4 flex items-center justify-center gap-2 transition-all ${activeTab === "logs" ? "bg-blue-50 text-blue-600 border-b-2 border-blue-600" : "text-gray-500 hover:bg-gray-50"}`}
        >
          <History size={20} />
          <span className="font-semibold">Lịch sử</span>
        </button>
        <button
          onClick={() => setActiveTab("users")}
          className={`flex-1 py-4 flex items-center justify-center gap-2 transition-all ${activeTab === "users" ? "bg-blue-50 text-blue-600 border-b-2 border-blue-600" : "text-gray-500 hover:bg-gray-50"}`}
        >
          <Users size={20} />
          <span className="font-semibold">Nhân sự</span>
        </button>
        <button
          onClick={() => setActiveTab("system")}
          className={`flex-1 py-4 flex items-center justify-center gap-2 transition-all ${activeTab === "system" ? "bg-blue-50 text-blue-600 border-b-2 border-blue-600" : "text-gray-500 hover:bg-gray-50"}`}
        >
          <Settings size={20} />
          <span className="font-semibold">Hệ thống</span>
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-6">
        {loading ? (
          <div className="flex items-center justify-center h-full">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <>
            {activeTab === "logs" && (
              <div className="space-y-4">
                <div className="flex justify-between items-center mb-4">
                  <h3 className="text-xl font-bold text-gray-800">
                    Nhật ký hoạt động
                  </h3>
                  <select
                    value={filterType}
                    onChange={(e) => setFilterType(e.target.value)}
                    className="px-4 py-2 bg-gray-50 border border-gray-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="">Tất cả loại</option>
                    <option value="checkin">Check-in</option>
                    <option value="enroll">Enroll</option>
                    <option value="reenroll">Re-enroll</option>
                  </select>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="text-gray-400 border-b border-gray-50">
                        <th className="py-3 px-4 font-medium uppercase text-xs">
                          Thời gian
                        </th>
                        <th className="py-3 px-4 font-medium uppercase text-xs">
                          Nhân viên
                        </th>
                        <th className="py-3 px-4 font-medium uppercase text-xs">
                          Loại
                        </th>
                        <th className="py-3 px-4 font-medium uppercase text-xs">
                          Trạng thái
                        </th>
                        <th className="py-3 px-4 font-medium uppercase text-xs">
                          Score
                        </th>
                        <th className="py-3 px-4 font-medium uppercase text-xs">
                          Liveness
                        </th>
                        <th className="py-3 px-4 font-medium uppercase text-xs">
                          Lý do
                        </th>
                      </tr>
                    </thead>
                    <tbody>
                      {logs.map((log) => (
                        <tr
                          key={log.id}
                          className="border-b border-gray-50 hover:bg-gray-50 transition-colors"
                        >
                          <td className="py-4 px-4 text-sm text-gray-600">
                            {new Date(log.timestamp).toLocaleString()}
                          </td>
                          <td className="py-4 px-4">
                            <div className="flex flex-col">
                              <span className="font-bold text-gray-800">
                                {log.name || "---"}
                              </span>
                              <span className="text-xs text-gray-400">
                                {log.employee_id || "UNKNOWN"}
                              </span>
                            </div>
                          </td>
                          <td className="py-4 px-4">
                            <span className="px-2 py-1 bg-gray-100 text-gray-600 rounded-lg text-xs font-medium">
                              {log.type || "checkin"}
                            </span>
                          </td>
                          <td className="py-4 px-4 font-bold text-xs">
                            <span className={getStatusColor(log.status)}>
                              {log.status}
                            </span>
                          </td>
                          <td className="py-4 px-4 text-sm font-mono">
                            {log.score ? log.score.toFixed(4) : "---"}
                          </td>
                          <td className="py-4 px-4 text-sm font-mono">
                            {log.liveness_score
                              ? log.liveness_score.toFixed(4)
                              : "---"}
                          </td>
                          <td className="py-4 px-4 text-xs text-gray-400">
                            {log.reason || "---"}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {activeTab === "users" && (
              <div className="space-y-4">
                <h3 className="text-xl font-bold text-gray-800 mb-4">
                  Danh sách nhân sự
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {employees.map((emp) => (
                    <div
                      key={emp.employee_id}
                      className="p-4 bg-gray-50 rounded-2xl border border-gray-100 flex justify-between items-center group"
                    >
                      <div>
                        <h4 className="font-bold text-gray-800">{emp.name}</h4>
                        <p className="text-sm text-gray-500">
                          {emp.employee_id}
                        </p>
                        <p className="text-xs text-gray-400 mt-1">
                          {emp.department || "No department"}
                        </p>
                      </div>
                      <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                        <button
                          onClick={() => handleDeleteUser(emp.employee_id)}
                          className="p-2 text-red-500 hover:bg-red-50 rounded-xl transition-colors"
                        >
                          <Trash2 size={18} />
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {activeTab === "system" && (
              <div className="space-y-8">
                {/* Health & Stats */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  <div className="p-6 bg-blue-50 rounded-3xl border border-blue-100">
                    <div className="flex items-center gap-3 text-blue-600 mb-2">
                      <Activity size={24} />
                      <span className="font-bold">Trạng thái</span>
                    </div>
                    <div className="text-2xl font-black text-blue-900 flex items-center gap-2">
                      {health?.status === "healthy" ? (
                        <>
                          <CheckCircle className="text-green-500" size={20} />{" "}
                          Healthy
                        </>
                      ) : (
                        <>
                          <AlertTriangle className="text-red-500" size={20} />{" "}
                          Degraded
                        </>
                      )}
                    </div>
                  </div>
                  <div className="p-6 bg-purple-50 rounded-3xl border border-purple-100">
                    <div className="flex items-center gap-3 text-purple-600 mb-2">
                      <Database size={24} />
                      <span className="font-bold">FAISS Index</span>
                    </div>
                    <div className="text-2xl font-black text-purple-900">
                      {health?.faiss_count || 0} vectors
                    </div>
                  </div>
                  <div className="p-6 bg-orange-50 rounded-3xl border border-orange-100">
                    <div className="flex items-center gap-3 text-orange-600 mb-2">
                      <Users size={24} />
                      <span className="font-bold">Nhân sự</span>
                    </div>
                    <div className="text-2xl font-black text-orange-900">
                      {stats?.total_employees || 0} người
                    </div>
                  </div>
                  <div className="p-6 bg-green-50 rounded-3xl border border-green-100">
                    <div className="flex items-center gap-3 text-green-600 mb-2">
                      <Shield size={24} />
                      <span className="font-bold">Check-in Rate</span>
                    </div>
                    <div className="text-2xl font-black text-green-900">
                      {stats ? (stats.success_rate * 100).toFixed(0) : 0}%
                    </div>
                  </div>
                </div>

                {/* Configuration Snippet (Read-only for now in UI) */}
                <div className="space-y-4">
                  <div className="flex justify-between items-center">
                    <h3 className="text-xl font-bold text-gray-800">
                      Cấu hình hệ thống
                    </h3>
                    <button
                      onClick={fetchData}
                      className="p-2 text-blue-600 hover:bg-blue-50 rounded-xl flex items-center gap-2 transition-colors"
                    >
                      <RefreshCcw size={18} />
                      <span className="text-sm font-semibold">Làm mới</span>
                    </button>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="p-6 bg-gray-50 rounded-3xl border border-gray-100 space-y-4">
                      <h4 className="font-bold text-gray-700 border-b border-gray-200 pb-2">
                        Ngưỡng AI (Thresholds)
                      </h4>
                      <div className="space-y-3">
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">
                            Similarity Threshold
                          </span>
                          <span className="text-sm font-bold text-gray-800">
                            {config?.recognition?.similarity_threshold}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">
                            Liveness Threshold
                          </span>
                          <span className="text-sm font-bold text-gray-800">
                            {config?.liveness?.threshold}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">
                            Detection Conf
                          </span>
                          <span className="text-sm font-bold text-gray-800">
                            {config?.detection?.conf_threshold}
                          </span>
                        </div>
                      </div>
                    </div>
                    <div className="p-6 bg-gray-50 rounded-3xl border border-gray-100 space-y-4">
                      <h4 className="font-bold text-gray-700 border-b border-gray-200 pb-2">
                        Hệ thống & Camera
                      </h4>
                      <div className="space-y-3">
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">Uptime</span>
                          <span className="text-sm font-bold text-gray-800">
                            {health?.uptime}s
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">Threads</span>
                          <span className="text-sm font-bold text-gray-800">
                            {config?.runtime?.num_threads}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-sm text-gray-500">
                            Anti-Spam
                          </span>
                          <span className="text-sm font-bold text-gray-800">
                            {config?.checkin?.anti_spam_seconds}s
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default SettingsView;
