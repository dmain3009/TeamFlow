import type { DashboardMetrics } from '../../api/client'

interface WipGaugeProps {
  wip: DashboardMetrics['wip']
}

export default function WipGauge({ wip }: WipGaugeProps) {
  const percent = Math.min(wip.utilization_percent, 100)
  const limitLabel = wip.limit != null ? `/ ${wip.limit}` : ''

  return (
    <div className="wip-gauge">
      <div className="wip-gauge__value">
        <span className="wip-gauge__current">{wip.current}</span>
        <span className="wip-gauge__limit">{limitLabel}</span>
      </div>
      {wip.limit != null ? (
        <>
          <div className="wip-gauge__bar">
            <div
              className={`wip-gauge__fill${wip.is_breached ? ' wip-gauge__fill--breached' : ''}`}
              style={{ width: `${percent}%` }}
            />
          </div>
          <p className="wip-gauge__meta">
            {wip.utilization_percent.toFixed(0)}% лимита
            {wip.is_breached && <span className="wip-gauge__breach"> — превышен</span>}
          </p>
        </>
      ) : (
        <p className="wip-gauge__meta">Лимит WIP не задан</p>
      )}
    </div>
  )
}
