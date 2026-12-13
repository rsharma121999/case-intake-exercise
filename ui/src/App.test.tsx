import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from './App';

describe('review workspace',()=>{
  it('shows loading while catalog and documents are fetched',()=>{
    render(<App/>);
    expect(screen.getByText('Loading review workspace…')).toBeInTheDocument();
  });
});
