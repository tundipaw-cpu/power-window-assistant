import './PowerRestored.css'
import { useState, useEffect } from 'react'
import { API_URL } from './config'

function PowerRestored({ onBack }) {
    // Store the recovery plan returned by FastAPI.
    const [recoveryPlan, setRecoveryPlan] = useState(null)

    // Store device details for displaying names in the checklist.
    const [recoveryDevices, setRecoveryDevices] = useState([])

    // Track loading and API connection errors.
    const [recoveryLoading, setRecoveryLoading] = useState(false)
    const [recoveryError, setRecoveryError] = useState('')

    const loadRecoveryPlan = async () => {
        // Start loading and clear previous errors.
        setRecoveryLoading(true)
        setRecoveryError('')

        try {
            // Request the latest recovery plan from FastAPI.
            const planResponse = await fetch(
                `${API_URL}/evaluate-power-restored`
            )

            if (!planResponse.ok) {
                throw new Error(`Recovery API returned ${planResponse.status}`)
            }

            // Request device names from the shared SQLite-backed API.
            const devicesResponse = await fetch(
                `${API_URL}/devices`
            )

            if (!devicesResponse.ok) {
                throw new Error(`Devices API returned ${devicesResponse.status}`)
            }

            // Convert both API responses into JavaScript objects.
            const planData = await planResponse.json()
            const devicesData = await devicesResponse.json()

            // Save the successfully loaded data.
            setRecoveryDevices(devicesData.devices)
            setRecoveryPlan(planData)

        } catch (error) {
            // Clear outdated information if the request fails.
            setRecoveryPlan(null)
            setRecoveryDevices([])
            setRecoveryError('Unable to load recovery plan')
            console.error('Recovery plan loading failed:', error)

        } finally {
            // Finish the loading state.
            setRecoveryLoading(false)
        }
    }
    useEffect(() => {
        loadRecoveryPlan()
    }, [])
    return (
        <main className='recovery-page'>
            <button type='button' onClick={onBack}>
                Back to home
            </button>
            <h1>Power Restored</h1>
            <button type="button" onClick={loadRecoveryPlan} disabled={recoveryLoading}>
                {recoveryLoading ? 'Loading...' : "Refresh Recovery Plan"}
            </button>
            {recoveryError && (
                <p role="alert">{recoveryError}</p>
            )}
            <p>
                Electricity has returned. Review your recovery actions
                before resuming normal device usage
            </p>
            <section>
                <h2>Recovery Checklist</h2>
                {/* Explain that checklist order is not a switching sequence. */}
                <p className="recovery-safety-note">
                    Safety note: Recovery actions are prioritized recommendations,
                    not instructions to switch devices on in this order.
                    Restore electrical loads gradually and follow equipment
                    safety instructions.
                </p>
                {!recoveryPlan ? (
                    <p>Recovery plan is not available yet.</p>
                ) : (
                    <div>
                        {/* Display the number of recovery actions. */}
                        <p>Devices checked: {recoveryPlan.device_count}</p>
                        <p>Recovery actions: {recoveryPlan.action_count}</p>

                        {/* Show a positive message when no actions are needed. */}
                        {recoveryPlan.readiness_list.length === 0 ? (
                            <p>No immediate recovery actions required.</p>
                        ) : (
                            <div>
                                {/* Render the recovery actions in backend-defined order. */}
                                {recoveryPlan.readiness_list.map((item) => (
                                    <div className="recovery-action" key={item.device_id}>
                                        <h3>Step {item.step}</h3>

                                        {/* Find the device name using its ID. */}
                                        <p>
                                            Device: {
                                                recoveryDevices.find(
                                                    (device) => device.id === item.device_id
                                                )?.name?.trim() || `Device #${item.device_id}`
                                            }
                                        </p>

                                        <p>Priority: {item.priority}</p>
                                        <p>Action: {item.recommendation}</p>
                                        <p>Action type: {item.action_type}</p>
                                        <p>Urgency score: {item.urgency_score}</p>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </section>
            <section>
                <h2>Recovery Guidance</h2>
                <p>
                    Restore essential devices carefully. Avoid switching
                    multiple high-power appliances pn simulaneously.
                </p>
            </section>
        </main>
    )
}
export default PowerRestored