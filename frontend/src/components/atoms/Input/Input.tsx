'use client';

import { forwardRef, InputHTMLAttributes } from 'react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib/utils';

// Input variants configuration
const inputVariants = cva(
  'flex w-full rounded-lg border bg-bg-primary px-3 py-2 text-sm file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-text-tertiary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-500/20 focus-visible:border-primary-500 disabled:cursor-not-allowed disabled:opacity-50',
  {
    variants: {
      variant: {
        default: 'border-border-primary',
        error: 'border-error focus-visible:ring-error/20 focus-visible:border-error',
        success: 'border-success focus-visible:ring-success/20 focus-visible:border-success',
      },
    },
    defaultVariants: {
      variant: 'default',
    },
  }
);

// Input props
export interface InputProps extends InputHTMLAttributes<HTMLInputElement>, VariantProps<typeof inputVariants> {
  errorMessage?: string;
}

// Input component
const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ className, variant, errorMessage, type, ...props }, ref) => {
    return (
      <div className="flex flex-col gap-1">
        <input
          type={type}
          className={cn(inputVariants({ variant, className }))}
          ref={ref}
          {...props}
        />
        {errorMessage && (
          <p className="text-sm text-error" role="alert">
            {errorMessage}
          </p>
        )}
      </div>
    );
  }
);

Input.displayName = 'Input';

export { Input, inputVariants };
