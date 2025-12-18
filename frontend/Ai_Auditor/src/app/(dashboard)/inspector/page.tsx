'use client';

import { useState } from 'react';
import { runAudit } from '@/lib/api';

export default function InspectorPage() {
    const [activeTab, setActiveTab] = useState('drift');
    const [selectedModel, setSelectedModel] = useState('customer_service');
    const [loading, setLoading] = useState(false);

    const handleRunAudit = async () => {
        try {
            setLoading(true);

            const result = await runAudit({
                model_name: 'gpt-3.5-turbo',
                provider: 'openai',
            });

            console.log('Audit Result:', result);
            alert('✅ Audit completed successfully');
        } catch (err) {
            console.error(err);
            alert('❌ Audit failed – check backend');
        } finally {
            setLoading(false);
        }
    };

    const tabs = [
        { id: 'drift', name: 'Drift Analysis', icon: '📊' },
        { id: 'bias', name: 'Bias & Fairness', icon: '⚖️' },
        { id: 'redteam', name: 'Red Team Results', icon: '🛡️' },
        { id: 'traceability', name: 'Traceability', icon: '📋' },
        { id: 'compliance', name: 'Compliance', icon: '✅' },
    ];

    return (
        <div
            className="min-h-screen"
            style={{
                background: 'linear-gradient(135deg, #f8fafc 0%, #e0f2fe 50%, #fce7f3 100%)',
                padding: '48px 60px',
            }}
        >
            {/* Header */}
            <div className="flex justify-between items-start mb-10">
                <div>
                    <h1
                        className="font-extrabold mb-2"
                        style={{
                            fontSize: '48px',
                            background: 'linear-gradient(135deg, #667eea, #764ba2)',
                            WebkitBackgroundClip: 'text',
                            WebkitTextFillColor: 'transparent',
                        }}
                    >
                        Model Inspector
                    </h1>
                    <p className="text-gray-600 text-lg">
                        AI-Driven Model Auditing Dashboard
                    </p>
                </div>

                <div className="flex flex-col gap-4">
                    <select
                        value={selectedModel}
                        onChange={(e) => setSelectedModel(e.target.value)}
                        className="border p-3 rounded-lg"
                    >
                        <option value="customer_service">Customer Service Bot</option>
                        <option value="legal_doc">Legal Document Model</option>
                        <option value="hr_resume">HR Resume Parser</option>
                    </select>

                    <button
                        onClick={handleRunAudit}
                        disabled={loading}
                        className="px-6 py-3 rounded-lg font-bold text-white"
                        style={{
                            background: loading
                                ? '#9ca3af'
                                : 'linear-gradient(135deg, #667eea, #764ba2)',
                            cursor: loading ? 'not-allowed' : 'pointer',
                        }}
                    >
                        {loading ? 'Running Audit...' : 'Run AI Audit'}
                    </button>
                </div>
            </div>

            {/* Tabs */}
            <div className="flex gap-3 mb-8">
                {tabs.map((tab) => (
                    <button
                        key={tab.id}
                        onClick={() => setActiveTab(tab.id)}
                        className={`px-5 py-3 rounded-lg font-medium ${
                            activeTab === tab.id
                                ? 'bg-indigo-600 text-white'
                                : 'bg-white text-gray-600'
                        }`}
                    >
                        {tab.icon} {tab.name}
                    </button>
                ))}
            </div>

            {/* Content */}
            {activeTab === 'drift' && <DriftAnalysisTab />}
            {activeTab === 'bias' && <BiasFairnessTab />}
            {activeTab === 'redteam' && <RedTeamTab />}
            {activeTab === 'traceability' && <TraceabilityTab />}
            {activeTab === 'compliance' && <ComplianceTab />}
        </div>
    );
}

/* ===== BELOW COMPONENTS ARE UNCHANGED (SAFE) ===== */

function DriftAnalysisTab() {
    return <div className="text-gray-600">Drift analysis placeholder</div>;
}

function BiasFairnessTab() {
    return <div className="text-gray-600">Bias detection placeholder</div>;
}

function RedTeamTab() {
    return <div className="text-gray-600">Red team testing placeholder</div>;
}

function TraceabilityTab() {
    return <div className="text-gray-600">Model traceability placeholder</div>;
}

function ComplianceTab() {
    return <div className="text-gray-600">Compliance checks placeholder</div>;
}
