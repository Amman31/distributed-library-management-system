import { REGIONS } from '../types'
import './RegionSelection.css'

interface RegionSelectionProps {
  onSelectRegion: (region: string) => void
}

export default function RegionSelection({ onSelectRegion }: RegionSelectionProps) {
  return (
    <div className="app-container">
      <div className="region-selection">
        <h1>Distributed Library Management System</h1>
        <p>Select a regional database to continue</p>
        <div className="region-buttons">
          {REGIONS.map(region => (
            <button
              key={region.name}
              className="region-button"
              onClick={() => onSelectRegion(region.name)}
            >
              <span className="region-name">{region.displayName}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  )
}

