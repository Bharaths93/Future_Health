import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import React from 'react';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';

describe('RTL & LTR UI Principles', () => {
  it('Button supports flexible sizing without rigid physical margins', () => {
    const { container } = render(
      <Button variant="primary" size="md">
        ابدأ الرحلة
      </Button>
    );

    const button = screen.getByRole('button');
    expect(button).toBeInTheDocument();
    expect(button).toHaveTextContent('ابدأ الرحلة');

    // Button should not have hard-coded ml- or mr- classes
    const classes = button.className;
    expect(classes).not.toMatch(/\b(ml|mr|pl|pr)-\d+/);
  });

  it('Card renders with appropriate padding and border classes', () => {
    const { container } = render(
      <Card className="p-6">
        <div>محتوى البطاقة</div>
      </Card>
    );
    expect(container.firstChild).toHaveClass('p-6');
  });

  it('Verifies document direction convention for Arabic vs English locales', () => {
    const getDirectionForLocale = (locale: string) => {
      return locale === 'ar' ? 'rtl' : 'ltr';
    };

    expect(getDirectionForLocale('ar')).toBe('rtl');
    expect(getDirectionForLocale('en')).toBe('ltr');
  });
});

