// src/components/ResultView.jsx
import { useState, useEffect } from "react";
import api from "../api/api";
import React from "react";

export default function ResultView({ contractId }) {
  const [contractData, setContractData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [activeSection, setActiveSection] = useState("overview");

  useEffect(() => {
    fetchContractData();
  }, [contractId]);

  const fetchContractData = async () => {
      try {
      setLoading(true);
      const response = await api.get(`/contracts/${contractId}`);
      setContractData(response.data.data);
      } catch (err) {
      console.error("Failed to fetch contract data:", err);
      setError("Failed to load contract data. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return "text-green-600";
    if (score >= 60) return "text-yellow-600";
    return "text-red-600";
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return "text-green-600";
    if (confidence >= 0.6) return "text-yellow-600";
    return "text-red-600";
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
        {error}
      </div>
    );
  }

  if (!contractData) {
    return (
      <div className="text-center text-gray-500 py-8">
        No contract data available.
      </div>
    );
  }

  const sections = [
    { id: "overview", name: "Overview", icon: "📊" },
    { id: "parties", name: "Parties", icon: "👥" },
    { id: "financial", name: "Financial", icon: "💰" },
    { id: "payment", name: "Payment", icon: "💳" },
    { id: "sla", name: "SLA", icon: "📋" },
    { id: "scoring", name: "Scoring", icon: "🎯" }
  ];

  return (
    <div className="bg-white rounded-lg shadow-md">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">
              Contract Analysis Results
            </h3>
            <p className="text-sm text-gray-500">
              {contractData.filename} • ID: {contractData.contract_id}
            </p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-blue-600">
              {contractData.overall_score?.toFixed(1) || "N/A"}%
            </div>
            <div className="text-sm text-gray-500">Overall Score</div>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="border-b border-gray-200">
        <nav className="flex space-x-8 px-6">
          {sections.map((section) => (
            <button
              key={section.id}
              onClick={() => setActiveSection(section.id)}
              className={`py-4 px-1 border-b-2 font-medium text-sm flex items-center space-x-2 ${
                activeSection === section.id
                  ? "border-blue-500 text-blue-600"
                  : "border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300"
              }`}
            >
              <span>{section.icon}</span>
              <span>{section.name}</span>
            </button>
          ))}
        </nav>
      </div>

      {/* Content Sections */}
      <div className="p-6">
        {activeSection === "overview" && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="bg-blue-50 p-4 rounded-lg">
                <h4 className="font-semibold text-blue-900 mb-2">Upload Date</h4>
                <p className="text-blue-700">
                  {new Date(contractData.upload_date).toLocaleDateString()}
                </p>
              </div>
              <div className="bg-green-50 p-4 rounded-lg">
                <h4 className="font-semibold text-green-900 mb-2">Status</h4>
                <p className="text-green-700 capitalize">{contractData.processing_status}</p>
              </div>
              <div className="bg-purple-50 p-4 rounded-lg">
                <h4 className="font-semibold text-purple-900 mb-2">Contract Term</h4>
                <p className="text-purple-700">
                  {contractData.contract_term || "Not specified"}
                </p>
              </div>
            </div>

            {contractData.effective_date && (
              <div className="bg-gray-50 p-4 rounded-lg">
                <h4 className="font-semibold text-gray-900 mb-2">Effective Date</h4>
                <p className="text-gray-700">{contractData.effective_date}</p>
              </div>
            )}

            {contractData.governing_law && (
              <div className="bg-gray-50 p-4 rounded-lg">
                <h4 className="font-semibold text-gray-900 mb-2">Governing Law</h4>
                <p className="text-gray-700">{contractData.governing_law}</p>
              </div>
            )}
          </div>
        )}

        {activeSection === "parties" && (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold mb-4">Contract Parties</h4>
            {contractData.parties && contractData.parties.length > 0 ? (
              contractData.parties.map((party, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <h5 className="font-semibold text-gray-900">{party.name}</h5>
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                      party.type === "customer" ? "bg-blue-100 text-blue-800" :
                      party.type === "vendor" ? "bg-green-100 text-green-800" :
                      "bg-gray-100 text-gray-800"
                    }`}>
                      {party.type}
                    </span>
                  </div>
                  {party.legal_entity && (
                    <p className="text-sm text-gray-600 mb-1">
                      Legal Entity: {party.legal_entity}
                    </p>
                  )}
                  {party.contact_info && Object.keys(party.contact_info).length > 0 && (
                    <div className="text-sm text-gray-600">
                      <p>Contact: {Object.entries(party.contact_info).map(([k, v]) => `${k}: ${v}`).join(", ")}</p>
                    </div>
                  )}
                </div>
              ))
            ) : (
              <p className="text-gray-500">No party information extracted.</p>
            )}
          </div>
        )}

        {activeSection === "financial" && (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold mb-4">Financial Details</h4>
            
            {contractData.financial_details && (
              <div className="space-y-4">
                {contractData.financial_details.total_contract_value && (
                  <div className="bg-green-50 p-4 rounded-lg">
                    <h5 className="font-semibold text-green-900 mb-2">Total Contract Value</h5>
                    <p className="text-2xl font-bold text-green-700">
                      {contractData.financial_details.currency || "$"}{contractData.financial_details.total_contract_value.toLocaleString()}
                    </p>
                  </div>
                )}

                {contractData.financial_details.line_items && contractData.financial_details.line_items.length > 0 && (
                  <div>
                    <h5 className="font-semibold text-gray-900 mb-3">Line Items</h5>
                    <div className="space-y-2">
                      {contractData.financial_details.line_items.map((item, index) => (
                        <div key={index} className="flex justify-between items-center p-3 bg-gray-50 rounded">
                          <span className="text-gray-700">{item.description}</span>
                          <span className="font-medium text-gray-900">
                            {item.quantity && `${item.quantity} × `}
                            {item.unit_price && `${contractData.financial_details.currency || "$"}${item.unit_price}`}
                            {item.total_price && `${contractData.financial_details.currency || "$"}${item.total_price}`}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {contractData.revenue_classification && (
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <h5 className="font-semibold text-blue-900 mb-2">Revenue Classification</h5>
                    <p className="text-blue-700 capitalize">
                      {contractData.revenue_classification.payment_type} payment
                      {contractData.revenue_classification.billing_cycle && ` • ${contractData.revenue_classification.billing_cycle} billing`}
                      {contractData.revenue_classification.auto_renewal && " • Auto-renewal"}
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {activeSection === "payment" && (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold mb-4">Payment Structure</h4>
            
            {contractData.payment_structure && (
              <div className="space-y-4">
                {contractData.payment_structure.payment_terms && (
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <h5 className="font-semibold text-blue-900 mb-2">Payment Terms</h5>
                    <p className="text-blue-700">{contractData.payment_structure.payment_terms}</p>
                  </div>
                )}

                {contractData.payment_structure.payment_methods && contractData.payment_structure.payment_methods.length > 0 && (
                  <div>
                    <h5 className="font-semibold text-gray-900 mb-3">Payment Methods</h5>
                    <div className="flex flex-wrap gap-2">
                      {contractData.payment_structure.payment_methods.map((method, index) => (
                        <span key={index} className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm">
                          {method}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {contractData.payment_structure.due_dates && contractData.payment_structure.due_dates.length > 0 && (
                  <div>
                    <h5 className="font-semibold text-gray-900 mb-3">Due Dates</h5>
                    <div className="space-y-2">
                      {contractData.payment_structure.due_dates.map((date, index) => (
                        <div key={index} className="p-2 bg-gray-50 rounded">
                          {new Date(date).toLocaleDateString()}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {activeSection === "sla" && (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold mb-4">Service Level Agreement</h4>
            
            {contractData.service_level_agreement && (
              <div className="space-y-4">
                {contractData.service_level_agreement.performance_metrics && contractData.service_level_agreement.performance_metrics.length > 0 && (
                  <div>
                    <h5 className="font-semibold text-gray-900 mb-3">Performance Metrics</h5>
                    <div className="space-y-2">
                      {contractData.service_level_agreement.performance_metrics.map((metric, index) => (
                        <div key={index} className="p-2 bg-gray-50 rounded text-sm">
                          {metric}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {contractData.service_level_agreement.penalty_clauses && contractData.service_level_agreement.penalty_clauses.length > 0 && (
                  <div>
                    <h5 className="font-semibold text-gray-900 mb-3">Penalty Clauses</h5>
                    <div className="space-y-2">
                      {contractData.service_level_agreement.penalty_clauses.map((clause, index) => (
                        <div key={index} className="p-2 bg-red-50 rounded text-sm text-red-700">
                          {clause}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {contractData.service_level_agreement.support_terms && (
                  <div className="bg-green-50 p-4 rounded-lg">
                    <h5 className="font-semibold text-green-900 mb-2">Support Terms</h5>
                    <p className="text-green-700">{contractData.service_level_agreement.support_terms}</p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {activeSection === "scoring" && (
          <div className="space-y-6">
            <h4 className="text-lg font-semibold mb-4">Scoring & Gap Analysis</h4>
            
            {/* Overall Score */}
            <div className="bg-blue-50 p-6 rounded-lg text-center">
              <div className="text-4xl font-bold text-blue-600 mb-2">
                {contractData.overall_score?.toFixed(1) || "N/A"}%
              </div>
              <div className="text-blue-700 font-medium">Overall Contract Score</div>
            </div>

            {/* Category Scores */}
            {contractData.gap_analysis && contractData.gap_analysis.category_scores && (
              <div>
                <h5 className="font-semibold text-gray-900 mb-4">Category Breakdown</h5>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {Object.entries(contractData.gap_analysis.category_scores).map(([category, score]) => (
                    <div key={category} className="bg-gray-50 p-4 rounded-lg">
                      <div className="flex justify-between items-center mb-2">
                        <span className="font-medium text-gray-700 capitalize">
                          {category.replace(/_/g, " ")}
                        </span>
                        <span className={`font-bold ${getScoreColor(score.percentage)}`}>
                          {score.percentage}%
                        </span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className={`h-2 rounded-full ${
                            score.percentage >= 80 ? "bg-green-600" :
                            score.percentage >= 60 ? "bg-yellow-600" : "bg-red-600"
                          }`}
                          style={{ width: `${score.percentage}%` }}
                        ></div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Missing Fields */}
            {contractData.missing_fields && contractData.missing_fields.length > 0 && (
              <div>
                <h5 className="font-semibold text-red-900 mb-4">Missing Critical Fields</h5>
                <div className="bg-red-50 p-4 rounded-lg">
                  <div className="flex flex-wrap gap-2">
                    {contractData.missing_fields.map((field, index) => (
                      <span key={index} className="px-3 py-1 bg-red-100 text-red-800 rounded-full text-sm">
                        {field.replace(/_/g, " ")}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Confidence Scores */}
            {contractData.confidence_scores && Object.keys(contractData.confidence_scores).length > 0 && (
              <div>
                <h5 className="font-semibold text-gray-900 mb-4">Extraction Confidence</h5>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {Object.entries(contractData.confidence_scores).map(([field, confidence]) => (
                    <div key={field} className="flex justify-between items-center p-3 bg-gray-50 rounded">
                      <span className="text-gray-700 capitalize">{field.replace(/_/g, " ")}</span>
                      <span className={`font-medium ${getConfidenceColor(confidence)}`}>
                        {(confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}