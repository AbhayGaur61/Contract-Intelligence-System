// src/pages/Contract.jsx
import { useState } from "react";
import UploadForm from "../components/UploadForm";
import StatusCard from "../components/StatusCard";
import ResultView from "../components/ResultView";
import ContractList from "../components/ContractList";
import React from "react";

export default function Contract() {
  const [taskId, setTaskId] = useState(null);
  const [contractId, setContractId] = useState(null);
  const [activeTab, setActiveTab] = useState("upload"); // "upload" or "list"

  const handleUploadSuccess = (id) => {
    setContractId(id);
    setActiveTab("list"); // Switch to list view after upload
  };

  const handleProcessingComplete = (id) => {
    setContractId(id);
    setTaskId(null);
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Contract Management</h1>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="-mb-px flex space-x-8">
          <button
            onClick={() => setActiveTab("upload")}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === "upload"
                ? "border-blue-500 text-blue-600"
                : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
            }`}
          >
            Upload Contract
          </button>
          <button
            onClick={() => setActiveTab("list")}
            className={`py-2 px-1 border-b-2 font-medium text-sm ${
              activeTab === "list"
                ? "border-blue-500 text-blue-600"
                : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
            }`}
          >
            Contract List
          </button>
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === "upload" && (
        <div>
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-4">Upload New Contract</h2>
            <p className="text-gray-600 mb-4">
              Upload a PDF contract to automatically extract and analyze its contents.
            </p>
          </div>

          {!taskId && !contractId && (
            <UploadForm onUploadSuccess={handleUploadSuccess} />
          )}

          {taskId && !contractId && (
            <StatusCard taskId={taskId} onComplete={handleProcessingComplete} />
          )}

          {contractId && (
            <div className="mb-6">
              <ResultView contractId={contractId} />
              <button
                onClick={() => {
                  setContractId(null);
                  setTaskId(null);
                }}
                className="mt-4 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
              >
                Upload Another Contract
              </button>
            </div>
          )}
        </div>
      )}

      {activeTab === "list" && (
        <div>
          <div className="mb-6">
            <h2 className="text-xl font-semibold mb-4">Contract List</h2>
            <p className="text-gray-600 mb-4">
              View and manage all uploaded contracts with filtering and search capabilities.
            </p>
          </div>
          <ContractList />
        </div>
      )}
    </div>
  );
}