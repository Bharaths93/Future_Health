import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import React from 'react';
import { Ember } from '../components/ember';
import { BehaviorState } from '../../../packages/shared/api-contract/types';

describe('Ember Component State Mapping', () => {
  const allStates: BehaviorState[] = [
    'onboarding',
    'exploring',
    'starting',
    'maintaining',
    'struggling',
    'lapsed',
    'recovering',
    'maintenance',
    'clinical_escalation',
  ];

  it('renders without crashing for each of the 9 behavior states', () => {
    allStates.forEach((state) => {
      const { unmount } = render(<Ember state={state} />);
      const emberImg = screen.getByRole('img');
      expect(emberImg).toBeInTheDocument();
      unmount();
    });
  });

  it('lapsed state embodies "dimmed and paused" without red failure imagery or alert colors', () => {
    const { container } = render(<Ember state="lapsed" />);
    const html = container.innerHTML;

    // Must NOT contain aggressive red/failure alert classes
    expect(html).not.toContain('bg-red-');
    expect(html).not.toContain('text-red-');
    expect(html).not.toContain('border-red-');

    // Should display the light preserved badge
    expect(screen.getByText(/نورك محفوظ/i)).toBeInTheDocument();
    expect(screen.getByText(/Light preserved/i)).toBeInTheDocument();
  });

  it('recovering state has the dawn rose bloom indicator', () => {
    render(<Ember state="recovering" />);
    const emberImg = screen.getByRole('img');
    expect(emberImg).toHaveAttribute(
      'aria-label',
      expect.stringContaining('Dawn rose bloom')
    );
  });

  it('maintaining state reflects steady breathing in aria-label', () => {
    render(<Ember state="maintaining" />);
    const emberImg = screen.getByRole('img');
    expect(emberImg).toHaveAttribute(
      'aria-label',
      expect.stringContaining('Steady breathing')
    );
  });

  it('applies custom size classes properly', () => {
    const { rerender } = render(<Ember size="sm" />);
    expect(screen.getByRole('img')).toHaveClass('w-24', 'h-24');

    rerender(<Ember size="lg" />);
    expect(screen.getByRole('img')).toHaveClass('w-64');
  });

  it('respects reducedMotion by removing animation classes', () => {
    const { container } = render(<Ember state="maintaining" reducedMotion={true} />);
    const animatedElements = container.querySelectorAll('.animate-ember-breathe');
    expect(animatedElements.length).toBe(0);
  });
});

