import { useState } from 'react'

function RatingStars({ value = 0, onChange, readonly = false, size = 'medium' }) {
  const [hoverValue, setHoverValue] = useState(0)

  const displayValue = hoverValue || value

  const handleClick = (star) => {
    if (!readonly && onChange) {
      onChange(star)
    }
  }

  const sizeClass = `rating-stars-${size}`

  return (
    <div className={`rating-stars ${sizeClass} ${readonly ? 'readonly' : ''}`}>
      {[1, 2, 3, 4, 5].map((star) => (
        <span
          key={star}
          className={`star ${displayValue >= star ? 'active' : ''}`}
          onClick={() => handleClick(star)}
          onMouseEnter={() => !readonly && setHoverValue(star)}
          onMouseLeave={() => !readonly && setHoverValue(0)}
        >
          ★
        </span>
      ))}
      <style>{`
        .rating-stars {
          display: inline-flex;
          gap: 4px;
        }
        .rating-stars-medium .star {
          font-size: 24px;
        }
        .rating-stars-large .star {
          font-size: 36px;
        }
        .rating-stars .star {
          color: var(--color-border);
          cursor: pointer;
          transition: color 0.2s ease, transform 0.2s ease;
        }
        .rating-stars .star.active {
          color: var(--color-warning);
        }
        .rating-stars:not(.readonly) .star:hover {
          transform: scale(1.2);
        }
        .rating-stars.readonly .star {
          cursor: default;
        }
      `}</style>
    </div>
  )
}

export default RatingStars
