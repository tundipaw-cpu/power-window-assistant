import { useEffect, useState } from 'react'
import './App.css'
import UnexpectedOutage from './UnexpectedOutage'
import PowerRestored from './PowerRestored'

function App() {
  const [currentPage, setCurrentPage] = useState('home')
  const [backendStatus, setBackendStatus] = useState('Checking backend...')
  const [name, setName] = useState('')
  const [deviceType, setDeviceType] = useState('')
  const [state, setState] = useState('')
  const [priority, setPriority] = useState('Important')
  const [chargePercent, setChargePercent] = useState('')
  const [devices, setDevices] = useState([])
  const [deviceProfiles, setDeviceProfiles] = useState({})
  const [capacity, setCapacity] = useState('')
  const [cycleDuration, setCycleDuration] = useState('')
  const [powerOrBtu, setPowerOrBtu] = useState('')
  const [outputPower, setOutputPower] = useState('')
  const [readiness, setReadiness] = useState(null)
  const [readinessError, setReadinessError] = useState('')
  const [plannedOutage, setPlannedOutage] = useState(null)
  const [outageMinutes, setOutageMinutes] = useState('120')
  const [plannedOutageError, setPlannedOutageError] = useState('')
  const [editingDeviceId, setEditingDeviceId] = useState(null)
  const [editForm, setEditForm] = useState({ state: '', priority: '', charge_percent: '' })
  const [editError, setEditError] = useState('')


  useEffect(() => {
    fetch('http://127.0.0.1:8000/health')
      .then((response) => response.json())
      .then((data) => {
        if (data.status === 'ok') {
          setBackendStatus('Backend connected')
        }
      })
      .catch(() => {
        setBackendStatus('Backend connection failed')
      })
    loadDevices()
    loadDeviceProfiles()
    loadReadiness()
  }, [])
  const handleAddDevice = async () => {
    if (
      deviceProfiles[deviceType]?.needs_charge_percent &&
      (Number(chargePercent < 0 || Number(chargePercent > 100))
      )) {
      alert('Charge must be between 0 and 100')
      return
    }
    const response = await fetch('http://127.0.0.1:8000/devices', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        name: name,
        device_type: deviceType,
        state: state,
        priority: priority,
        charge_percent:
          deviceProfiles[deviceType]?.needs_charge_percent
            ? (chargePercent === '' ? null : Number(chargePercent))
            : null,
        capacity:
          deviceProfiles[deviceType]?.needs_capacity
            ? (chargePercent === '' ? null : Number(capacity))
            : null,
        cycle_duration:
          deviceProfiles[deviceType]?.needs_cycle_duration
            ? (cycleDuration === '' ? null : Number(cycleDuration))
            : null,

        power_or_btu:
          deviceProfiles[deviceType]?.needs_power_or_btu
            ? (powerOrBtu === '' ? null : Number(powerOrBtu))
            : null,

        output_power:
          deviceProfiles[deviceType]?.needs_output_power
            ? (outputPower === '' ? null : Number(outputPower))
            : null,
      }),
    })

    const data = await response.json()
    console.log(data)
    await loadDevices()
    await loadReadiness()

    setName('')
    setDeviceType('')
    setState('')
    setPriority('Important')
    setChargePercent('')
    setCapacity('')
    setCycleDuration('')
    setPowerOrBtu('')
    setOutputPower('')
  }
  const loadDevices = async () => {
    const response = await fetch('http://127.0.0.1:8000/devices')
    const data = await response.json()

    setDevices(data.devices)
  }
  const handleDeleteDevice = async (deviceId) => {
    console.log('Deleting device:', deviceId)

    const response = await fetch(
      `http://127.0.0.1:8000/devices/${deviceId}`,
      {
        method: 'DELETE',
      }
    )

    console.log('Delete status:', response.status)

    const data = await response.json()
    console.log('Delete response:', data)

    await loadDevices()
    await loadReadiness()
  }
  const handleStartEdit = (device) => {
    setEditingDeviceId(device.id)
    setEditForm({
      state: device.state ?? '',
      priority: device.priority ?? '',
      charge_percent: device.charge_percent ?? ''
    })
    setEditError('')
  }
  const handleSaveEdit = async () => {
    // Do not save if no device is selected.
    if (editingDeviceId === null) return

    // Validate the selected state and priority.
    const allowedStates = ['On', 'Off', 'Unknown', 'Charging']
    const allowedPriorities = ['Critical', 'Important', 'Optional']

    if (
      !allowedStates.includes(editForm.state) ||
      !allowedPriorities.includes(editForm.priority)
    ) {
      setEditError('Select a valid state and priority')
      return
    }

    // Prepare the fields that will be updated in SQLite.
    const updates = {
      state: editForm.state,
      priority: editForm.priority
    }

    // Validate battery charge only when it is provided.
    if (editForm.charge_percent !== '') {
      const charge = Number(editForm.charge_percent)

      if (!Number.isInteger(charge) || charge < 0 || charge > 100) {
        setEditError('Charge must be a whole number from 0 to 100')
        return
      }

      updates.charge_percent = charge
    }

    try {
      setEditError('')

      // Send the edited values to the FastAPI backend.
      const response = await fetch(
        `http://127.0.0.1:8000/devices/${editingDeviceId}`,
        {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(updates)
        }
      )

      if (!response.ok) {
        throw new Error(`Backend returned ${response.status}`)
      }

      // Reload devices to display the values saved in SQLite.
      await loadDevices()

      // Close the editing form after a successful update.
      setEditingDeviceId(null)
    } catch (error) {
      console.error('Device update failed:', error)
      setEditError('Unable to save device changes')
    }
  }
  const loadDeviceProfiles = async () => {
    const response = await fetch('http://127.0.0.1:8000/device-profiles')
    const data = await response.json()

    setDeviceProfiles(data.profiles)
  }
  const loadReadiness = async () => {
    try {

      setReadinessError('')
      const response = await fetch('http://127.0.0.1:8000/evaluate-all')
      if (!response.ok) {
        throw new Error(`Backend returned ${response.status}`)
      }
      const data = await response.json()

      setReadiness(data)
    } catch (error) {
      setReadiness(null)
      setReadinessError('Unable to load readiness evaluation')
      console.error('Readiness evaluation failed:', error)
    }
  }
  const loadPlannedOutage = async () => {
    setPlannedOutage('')
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/evaluate-planned-outage?time_until_outage_minutes=${outageMinutes}`
      )
      if (!response.ok) {
        throw new Error(`Backend returned ${response.status}`)
      }
      const data = await response.json()
      setPlannedOutage(data)
    } catch (error) {
      setPlannedOutage(null)
      setPlannedOutageError('Unable to update planned outage')
      console.error('Planned outage update failed:', error)
    }
  }
  if (currentPage === 'emergency') {
    return <UnexpectedOutage
      onBack={() => setCurrentPage('home')}
      onPowerRestored={() => setCurrentPage('recovery')} />
  }
  if (currentPage === 'recovery') {
    return <PowerRestored onBack={() => setCurrentPage('home')} />
  }
  return (
    <main>
      <h1>Power Window Assistant</h1>
      <button type="button" onClick={() => setCurrentPage('emergency')}>
        Open Emergency Mode
      </button>
      <p>Energy readiness planner for planned and unexpected power outages.</p>

      <p>{backendStatus}</p>
      <section>
        <h2>Power Available - Readiness Overview</h2>
        <button type="button" onClick={loadReadiness}>
          Refresh Readiness
        </button>
        {readinessError && <p> {readinessError} </p>}
        {readiness && (
          <div>
            <p>Status: {readiness.readiness_status}</p>
            <p>{readiness.readiness_message}</p>

            <p>Total actions: {readiness.action_count}</p>
            <p>Charge actions: {readiness.charge_count}</p>
            <p>Check actions: {readiness.check_count}</p>
            {/* Display the ordered action list returned by the backend.
    The backend determines priority and step numbers. */}
            <div className="device-card">
              <h3>Planned Outage - Update Plan</h3>
              <label htmlFor="outage-minutes">
                Time until outage (minutes):
              </label>

              <input
                id="outage-minutes"
                type="number"
                min="0"
                step="1"
                value={outageMinutes}
                onChange={(event) => setOutageMinutes(event.target.value)}
              />
              {/* Allow the user to request a new Planned Outage plan. */}
              <div className="device-card">
                <h3>Planned Outage — Update Plan</h3>

                {/* Enter the remaining time before the scheduled outage. */}
                <label htmlFor="outage-minutes">
                  Time until outage (minutes):
                </label>

                <input
                  id="outage-minutes"
                  type="number"
                  min="0"
                  step="1"
                  value={outageMinutes}
                  onChange={(event) => setOutageMinutes(event.target.value)}
                />

                {/* Recalculate the plan only when the user requests it. */}
                <button
                  type="button"
                  onClick={loadPlannedOutage}
                  disabled={
                    outageMinutes.trim() === '' ||
                    !Number.isSafeInteger(Number(outageMinutes)) ||
                    Number(outageMinutes) < 0
                  }
                >
                  Update Plan
                </button>

                {/* Show errors without replacing the Power Available dashboard. */}
                {plannedOutageError && <p>{plannedOutageError}</p>}

                {/* Show the key values returned by the Planned Outage API. */}
                {plannedOutage && (
                  <div>
                    <p>Mode: {plannedOutage.mode}</p>
                    <p>Actions required: {plannedOutage.action_count}</p>
                    <p>Safety buffer: {plannedOutage.safety_buffer_minutes} min</p>
                    <p>
                      Available preparation time:
                      {' '}{plannedOutage.available_preparation_minutes} min
                    </p>
                    <h4>Planned Outage Checklist</h4>
                    {plannedOutage.readiness_list.length === 0 ? (
                      <p>No actions currently required.</p>
                    ) : (
                      <div>
                        {plannedOutage.readiness_list.map((item) => (
                          <div className="device-card" key={item.device_id}>
                            <h4>Step {item.step}</h4>
                            <p>
                              Device: {devices.find((device) => device.id === item.device_id)?.name
                                || `Device #${item.device_id}`}
                            </p>
                            <p>Priority: {item.priority}</p>
                            <p>Action: {item.recommendation}</p>
                            {item.outage_advice && (
                              <p>Outage advice: {item.outage_advice}</p>
                            )}
                            <p>Urgency score: {item.urgency_score}</p>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
            <h3>Readiness Checklist</h3>

            {/* Show a positive message when there are no required actions. */}
            {readiness.readiness_list.length === 0 ? (
              <p>No actions currently required.</p>
            ) : (
              <div>
                {/* Render every action in the order provided by the Rule Engine. */}
                {readiness.readiness_list.map((item) => (
                  <div className="device-card" key={item.device_id}>

                    {/* Display the action number assigned by the backend. */}
                    <h4>Step {item.step}</h4>

                    {/* Show device information and its current importance. */}
                    <p>Device: {devices.find((device) => device.id === item.device_id)?.name
                      || `Device #${item.device_id}`
                    }
                    </p>
                    <p>Priority: {item.priority}</p>

                    {/* Explain the specific action required from the user. */}
                    <p>Action: {item.recommendation}</p>

                    {/* Identify whether the action is charging or checking. */}
                    <p>Action type: {item.action_type}</p>

                    {/* Show the urgency calculated by the Rule Engine. */}
                    <p>Urgency score: {item.urgency_score}</p>

                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </section>
      <section>
        <h2>Add device</h2>
        <input
          type="text"
          placeholder="Device name"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        <select
          value={deviceType}
          onChange={(e) => {
            const selectedType = e.target.value

            setDeviceType(selectedType)

            if (selectedType && deviceProfiles[selectedType]) {
              setPriority(deviceProfiles[selectedType].default_priority)
            }
          }}
        >
          <option value="">Select device type</option>

          {Object.keys(deviceProfiles).map((type) => (
            <option key={type} value={type}>
              {type}
            </option>
          ))}
        </select>
        {/* Select the current operating state of the device.
    Using fixed values prevents inconsistent user input. */}
        <select
          value={state}
          onChange={(e) => setState(e.target.value)}
        >
          {/* No state selected yet */}
          <option value="">Select current state</option>

          {/* The device is switched on */}
          <option value="On">On</option>

          {/* The device is switched off */}
          <option value="Off">Off</option>

          {/* The user cannot confirm the device state */}
          <option value="Unknown">Unknown</option>
        </select>
        <select
          value={priority}
          onChange={(e) => setPriority(e.target.value)}
        >
          <option value="Critical">Critical</option>
          <option value="Important">Important</option>
          <option value="Optional">Optional</option>
        </select>
        {deviceType &&
          deviceProfiles[deviceType]?.needs_charge_percent && (
            <input
              type="number"
              min="0"
              max="100"
              placeholder="Charge %"
              value={chargePercent}
              onChange={(e) => setChargePercent(e.target.value)}
            />
          )}
        {deviceType &&
          deviceProfiles[deviceType]?.needs_capacity && (
            <input
              type="number"
              placeholder="Capacity"
              value={capacity}
              onChange={(e) => setCapacity(e.target.value)}
            />
          )}
        {deviceType &&
          deviceProfiles[deviceType]?.needs_cycle_duration && (
            <input
              type="number"
              placeholder="Cycle duration (min)"
              value={cycleDuration}
              onChange={(e) => setCycleDuration(e.target.value)}
            />
          )}
        {deviceType &&
          deviceProfiles[deviceType]?.needs_power_or_btu && (
            <input
              type="number"
              placeholder="Power or BTU"
              value={powerOrBtu}
              onChange={(e) => setPowerOrBtu(e.target.value)}
            />
          )}
        {deviceType &&
          deviceProfiles[deviceType]?.needs_output_power && (
            <input
              type="number"
              placeholder="Output power"
              value={outputPower}
              onChange={(e) => setOutputPower(e.target.value)}
            />
          )}
        <button type="button" onClick={handleAddDevice}>Add device</button>
      </section>
      <section>
        <h2>My devices</h2>

        {devices.map((device) => (
          <div className="device-card" key={device.id}>
            <h3>{device.name}</h3>
            <p>Type: {device.device_type}</p>
            <p>State: {device.state}</p>
            <p>Priority: {device.priority}</p>
            {device.charge_percent !== null && (
              <p>Charge: {device.charge_percent}</p>
            )}
            {device.capacity !== null && (
              <p>Capacity: {device.capacity}</p>
            )}
            {device.cycle_duration !== null && (
              <p>Cycle duration: {device.cycle_duration} min</p>
            )}
            {device.power_or_btu !== null && (
              <p>Power or BTU: {device.power_or_btu}</p>
            )}
            {device.output_power !== null && (
              <p>Output Power: {device.output_power}</p>
            )}
            <button
              type="button"
              onClick={() => handleDeleteDevice(device.id)}>
              Delete
            </button>
            <button
              type="button"
              onClick={() => handleStartEdit(device)}>
              Edit
            </button>
            {editingDeviceId === device.id &&
              (<div className='device-edit-form'>
                <h4>Edit Device</h4>
                {/* Select the device state from supported options. */}
                <label>
                  State:
                  <select
                    value={editForm.state}
                    onChange={(e) =>
                      setEditForm({
                        ...editForm,
                        state: e.target.value
                      })
                    }
                  >
                    <option value="On">On</option>
                    <option value="Off">Off</option>
                    <option value="Unknown">Unknown</option>
                  </select>
                </label>
                <label>
                  Priority:
                  <select
                    value={editForm.priority}
                    onChange={(e) => setEditForm({ ...editForm, priority: e.target.value })}>
                    <option value="Critical">Critical</option>
                    <option value="Important">Important</option>
                    <option value="Optional">Optional</option>
                    <option value="Charging">Charging</option>
                  </select>
                </label>
                <label>
                  Charge (%):
                  <input
                    type="number"
                    min="0"
                    max="100"
                    value={editForm.charge_percent}
                    onChange={(e) => setEditForm({ ...editForm, charge_percent: e.target.value })} />
                </label>
                {/* Display an error if saving fails. */}
                {editError && <p className="error">{editError}</p>}

                {/* Save the edited device values to SQLite. */}
                <button
                  type="button"
                  onClick={handleSaveEdit}
                >
                  Save Changes
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setEditingDeviceId(null)
                    setEditError('')
                  }}>
                  Cancel
                </button>
              </div>
              )}
          </div>
        ))}
      </section>
    </main>
  )
}

export default App