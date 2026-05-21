import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Bell, Brain, Database, Save, Shield, Sliders, Webhook, Zap } from 'lucide-react';
import type { Settings as SettingsType } from '../lib/types';
import { api } from '../lib/api';

export default function Settings() {
  const [settings, setSettings] = useState<SettingsType | null>(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    api.getSettings().then(setSettings);
  }, []);

  const update = <K extends keyof SettingsType>(key: K, value: SettingsType[K]) => {
    setSettings(prev => prev ? { ...prev, [key]: value } : prev);
  };

  const save = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 1500);
  };

  if (!settings) return <div className="p-6 text-gray-500">Loading settings...</div>;

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="p-6 space-y-6 max-w-6xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold gradient-text">Command Configuration</h1>
          <p className="text-xs text-gray-500 font-mono mt-1">MODEL, TELEMETRY, ALERTING, AND RETENTION SETTINGS</p>
        </div>
        <button onClick={save} className="px-4 py-2 rounded-xl bg-aegis-green/10 text-aegis-green border border-aegis-green/20 text-xs font-mono hover:bg-aegis-green/20 transition-all flex items-center gap-2">
          <Save className="w-4 h-4" /> {saved ? 'Saved' : 'Save Changes'}
        </button>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <section className="glass-card rounded-xl p-5 space-y-4">
          <div className="flex items-center gap-2 text-aegis-green">
            <Database className="w-5 h-5" />
            <h2 className="font-semibold">API Connection</h2>
          </div>
          <label className="block">
            <span className="text-xs text-gray-500 font-mono">API Endpoint</span>
            <input value={settings.apiEndpoint} onChange={e => update('apiEndpoint', e.target.value)} className="mt-2 w-full bg-white/[0.03] border border-white/10 rounded-xl px-3 py-2 text-sm text-gray-200 focus:outline-none focus:border-aegis-green/30" />
          </label>
          <div className="grid grid-cols-2 gap-3">
            <label>
              <span className="text-xs text-gray-500 font-mono">Scan Interval (s)</span>
              <input type="number" value={settings.scanInterval} onChange={e => update('scanInterval', Number(e.target.value))} className="mt-2 w-full bg-white/[0.03] border border-white/10 rounded-xl px-3 py-2 text-sm text-gray-200" />
            </label>
            <label>
              <span className="text-xs text-gray-500 font-mono">Retention (days)</span>
              <input type="number" value={settings.retentionDays} onChange={e => update('retentionDays', Number(e.target.value))} className="mt-2 w-full bg-white/[0.03] border border-white/10 rounded-xl px-3 py-2 text-sm text-gray-200" />
            </label>
          </div>
        </section>

        <section className="glass-card rounded-xl p-5 space-y-4">
          <div className="flex items-center gap-2 text-aegis-blue">
            <Brain className="w-5 h-5" />
            <h2 className="font-semibold">AI Analysis Engine</h2>
          </div>
          <label className="block">
            <span className="text-xs text-gray-500 font-mono">Model Name</span>
            <input value={settings.aiModel.name} onChange={e => setSettings({ ...settings, aiModel: { ...settings.aiModel, name: e.target.value } })} className="mt-2 w-full bg-white/[0.03] border border-white/10 rounded-xl px-3 py-2 text-sm text-gray-200" />
          </label>
          <label className="block">
            <span className="text-xs text-gray-500 font-mono">Confidence Threshold: {settings.aiModel.confidenceThreshold}%</span>
            <input type="range" min="50" max="99" value={settings.aiModel.confidenceThreshold} onChange={e => setSettings({ ...settings, aiModel: { ...settings.aiModel, confidenceThreshold: Number(e.target.value) } })} className="mt-3 w-full accent-aegis-blue" />
          </label>
          <label className="flex items-center justify-between p-3 rounded-xl bg-white/[0.03] border border-white/5">
            <span className="text-sm text-gray-300 flex items-center gap-2"><Zap className="w-4 h-4 text-aegis-orange" /> Auto-mitigation</span>
            <input type="checkbox" checked={settings.aiModel.autoMitigate} onChange={e => setSettings({ ...settings, aiModel: { ...settings.aiModel, autoMitigate: e.target.checked } })} className="accent-aegis-green" />
          </label>
        </section>

        <section className="glass-card rounded-xl p-5 space-y-4">
          <div className="flex items-center gap-2 text-aegis-orange">
            <Sliders className="w-5 h-5" />
            <h2 className="font-semibold">Alert Thresholds</h2>
          </div>
          {(['critical', 'high', 'medium'] as const).map(level => (
            <label key={level} className="block">
              <span className="text-xs text-gray-500 font-mono capitalize">{level}: {settings.alertThresholds[level]} events/min</span>
              <input type="range" min="0" max="50" value={settings.alertThresholds[level]} onChange={e => setSettings({ ...settings, alertThresholds: { ...settings.alertThresholds, [level]: Number(e.target.value) } })} className="mt-3 w-full accent-aegis-orange" />
            </label>
          ))}
        </section>

        <section className="glass-card rounded-xl p-5 space-y-4">
          <div className="flex items-center gap-2 text-red-400">
            <Bell className="w-5 h-5" />
            <h2 className="font-semibold">Notification Channels</h2>
          </div>
          {(['email', 'slack', 'webhook'] as const).map(channel => (
            <label key={channel} className="flex items-center justify-between p-3 rounded-xl bg-white/[0.03] border border-white/5">
              <span className="text-sm text-gray-300 flex items-center gap-2 capitalize">{channel === 'webhook' ? <Webhook className="w-4 h-4" /> : <Shield className="w-4 h-4" />} {channel}</span>
              <input type="checkbox" checked={settings.notifications[channel]} onChange={e => setSettings({ ...settings, notifications: { ...settings.notifications, [channel]: e.target.checked } })} className="accent-aegis-green" />
            </label>
          ))}
          <input placeholder="Webhook URL" value={settings.notifications.webhookUrl} onChange={e => setSettings({ ...settings, notifications: { ...settings.notifications, webhookUrl: e.target.value } })} className="w-full bg-white/[0.03] border border-white/10 rounded-xl px-3 py-2 text-sm text-gray-200 placeholder-gray-600" />
        </section>
      </div>
    </motion.div>
  );
}
