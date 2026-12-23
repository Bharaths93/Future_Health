'use client';

import * as React from 'react';
import { cn } from '../../lib/utils';

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'subtle' | 'outline' | 'danger';
  size?: 'sm' | 'md' | 'lg' | 'icon';
  loading?: boolean;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', loading = false, disabled, children, ...props }, ref) => {
    const baseStyles =
      'inline-flex items-center justify-center font-medium transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-2 focus-visible:ring-offset-nightInk disabled:opacity-50 disabled:pointer-events-none select-none active:scale-[0.98]';

    const variants = {
      primary:
        'bg-ember text-nightInk font-semibold hover:bg-ember/90 shadow-glow-sm hover:shadow-glow-md active:bg-ember/80 border border-ember/30',
      secondary:
        'bg-deepDusk text-sand hover:bg-mutedDusk border border-sand/20 hover:border-sand/40',
      ghost:
        'bg-transparent text-sand hover:bg-deepDusk/80 text-onDark',
      subtle:
        'bg-sand/10 text-sand hover:bg-sand/20 border border-sand/10',
      outline:
        'border border-sand/30 bg-transparent text-sand hover:bg-deepDusk/60 hover:border-sand/60',
      danger:
        'bg-dawnRose/20 text-dawnRose border border-dawnRose/40 hover:bg-dawnRose/30 active:bg-dawnRose/40',
    };

    const sizes = {
      sm: 'min-h-[44px] ps-4 pe-4 py-2 text-sm rounded-md gap-2',
      md: 'min-h-[44px] ps-6 pe-6 py-2.5 text-base rounded-md gap-2.5',
      lg: 'min-h-[52px] ps-8 pe-8 py-3.5 text-lg rounded-lg gap-3',
      icon: 'min-h-[44px] min-w-[44px] p-2.5 rounded-full inline-flex items-center justify-center',
    };

    return (
      <button
        ref={ref}
        disabled={disabled || loading}
        className={cn(baseStyles, variants[variant], sizes[size], className)}
        {...props}
      >
        {loading ? (
          <span className="inline-flex items-center justify-center gap-2">
            <svg
              className="animate-spin h-4 w-4 text-current"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8v8H4z"
              />
            </svg>
            <span>{children}</span>
          </span>
        ) : (
          children
        )}
      </button>
    );
  }
);

Button.displayName = 'Button';
