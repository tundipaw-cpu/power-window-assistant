import './UnexpectedOutage.css'
import { useState, useEffect } from 'react'
import { API_URL } from './config'

function UnexpectedOutage({ onBack, onPowerRestored }) {
    const [emergencyPlan, setEmergencyPlan] = useState(null)
    const [emergencyError, setEmergencyError] = useState('')
    const [emergencyLoading, setEmergencyLoading] = useState(false)
    const [emergencyDevices, setEmergencyDevices] = useState([])
    const loadEmergencyPlan = async () => {
        setEmergencyLoading(true)
        setEmergencyError('')
        try {
            const response = await fetch(`${API_URL}/evaluate-unexpected-outage`)
            if (!response.ok) {
                throw new Error(`Backend returned ${response.status}`)
            }
            const data = await response.json()
            const devicesResponse = await fetch(`${API_URL}/devices`)
            if (!devicesResponse.ok) {
                throw new Error(`Devices API returned ${devicesResponse.status}`)
            }
            const devicesData = await devicesResponse.json()
            setEmergencyDevices(devicesData.devices)
            setEmergencyPlan(data)
        } catch (error) {
            setEmergencyDevices([])
            setEmergencyPlan(null)
            setEmergencyError('Unable to load emergency plan')
            console.error('Emergency plan loading failed:', error)
        } finally {
            setEmergencyLoading(false)
        }
    }
    useEffect(() => {
        loadEmergencyPlan()
    }, [])
    return (
        <main className='emergency-page'
        >
            <button type="button" onClick={onBack}>
                Return to Normal
            </button>
            <button type="button" onClick={onPowerRestored}>
                Power is Back
            </button>
            <h1>Unexpected Power Outage</h1>
            <button type="button" onClick={loadEmergencyPlan} disabled={emergencyLoading}>
                {emergencyLoading ? 'Loading...' : 'Refresh Emergency Plan'}
            </button>
            {emergencyError && (
                <p role="alert">{emergencyError}</p>
            )}
            {/* Show confirmation that emergency data was received. */}
            {emergencyPlan && (
                <div>
                    <p>Emergency plan loaded successfully.</p>
                    <p>Total devices: {emergencyPlan.device_count}</p>
                    <p>Emergency actions: {emergencyPlan.action_count}</p>
                    <p>Emergency tips: {emergencyPlan.emergency_tips.length}</p>
                </div>
            )}
            <p>
                Emergency mode - electricity is currently unavailable
            </p>
            <section>
                <h2>Emergency Checklist</h2>
                {!emergencyPlan ? (
                    <p>Press Refresh Emergency Plan to load actions.</p>
                ) : emergencyPlan.readiness_list.length === 0 ? (
                    <p>No immediate emergency actions required.</p>
                ) : (
                    <div>
                        {emergencyPlan.readiness_list.map((item) => (
                            <div className="emergency-action" key={item.device_id}>
                                <h3>Step {item.step}</h3>
                                <p>Device: {
                                    emergencyDevices.find(
                                        (device) => device.id === item.device_id
                                    )?.name || `Device #${item.device_id}`
                                }
                                </p>
                                <p>Priority: {item.priority}</p>
                                <p>Action: {item.recommendation}</p>
                                <p>Urgency score: {item.urgency_score}</p>
                            </div>
                        ))}
                    </div>
                )}
            </section>
            <section>
                <h2>Emergency Tips</h2>
                {!emergencyPlan ? (
                    <p>Press Refresh Emergency Plan to load safety tips</p>
                ) : (
                    <ul className='emergency-tips'>
                        {emergencyPlan.emergency_tips.map((tip, index) => (
                            <li key={index}>{tip}</li>
                        ))}
                    </ul>
                )}
            </section>
        </main>
    )
}

export default UnexpectedOutage