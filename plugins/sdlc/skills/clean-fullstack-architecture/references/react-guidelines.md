# React guidelines

How a component is styled, and how data reaches it through the layers.

## Styling Approach

Prefer styles co-located with the component, in this order. The `web-stack` skill names the component library (Mantine by default) and how it shares the page with Tailwind:

1. **The component library's own props** (`variant`, `color`, `size`) — for any control the library ships.
2. **Tailwind CSS utility classes** — for layout, spacing, and elements the library has no component for. Apply classes directly on JSX elements. Keep conditional class logic readable with `clsx` or `cn` helpers.
3. **Separate `.css` / `.module.css` files** — only for what the above cannot handle (complex keyframe animations, global resets).

**Rules:**
- Pick one approach per element and stay consistent within a file
- Global styles (resets, cascade layer order, CSS variables, font-face) live in a single top-level stylesheet (e.g. `src/styles/globals.css`)
- Design tokens (colors, spacing, radii, type, shadows, motion) are defined in one place and reached by their semantic names — never magic strings scattered across components (`design-system-rules`)

```tsx
// Preferred: Tailwind with cn() helper for conditional classes
import { cn } from '@/libs/cn';

export function Badge({ variant, children }: BadgeProps) {
  return (
    <span className={cn(
      'inline-flex items-center rounded-full px-2 py-1 text-xs font-medium',
      variant === 'success' && 'bg-bg-success-subtle text-text-success',
      variant === 'error' && 'bg-bg-danger-subtle text-text-danger',
    )}>
      {children}
    </span>
  );
}
```

## Data Fetching Flow: useQuery / useMutation + oRPC

Use **React Query** (`useQuery`, `useMutation`) as the data-fetching layer, with **oRPC** as the typed router when available. Never call service functions or fetch APIs directly in components or containers.

**Layer responsibilities:**

| Layer | Role |
|-------|------|
| `services/dto/` | The shapes the API actually returns — type-only, never seen above the service |
| `services/` or `features/<name>/services/` | Static-method service class per resource — calls the oRPC/HTTP client, returns domain models |
| `adapters/` or `features/<name>/adapters/` | Converts the service's DTOs into domain models |
| `features/<name>/hooks/` | Custom hooks wrapping `useQuery`/`useMutation` — single source of truth for a resource |
| `containers/` or `features/<name>/containers/` | Consumes the custom hook, passes data to dumb components |
| `domain/` | Transforms or validates the models returned from the hook before rendering |

The oRPC client is **infrastructure the service uses**, not a service itself: it is the typed
transport, so it stays behind the service class rather than being called from a hook.

**Canonical pattern:**

```typescript
// services/orpcClient.ts — transport, not a service: no domain operation, so no .service.ts
import { createORPCClient } from '@orpc/client';
export const orpc = createORPCClient<AppRouter>({ baseURL: '/api' });

// services/slide.service.ts — the only place the transport is touched
import type { Slide } from '@/models/presentation.model';
import { slideAdapter } from '@/adapters/slide.adapter';
import { orpc } from './orpcClient';
import type { SlideDto } from './dto/slide.dto';

export class SlideService {
  static async list(presentationId: string): Promise<Slide[]> {
    const dtos: SlideDto[] = await orpc.slides.list({ presentationId });
    return dtos.map(slideAdapter.toDomain);
  }

  static async reorder(presentationId: string, from: number, to: number): Promise<Slide[]> {
    const dtos: SlideDto[] = await orpc.slides.reorder({ presentationId, from, to });
    return dtos.map(slideAdapter.toDomain);
  }
}

// features/slides/hooks/useSlides.ts — custom query hook
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { SlideService } from '@/services/slide.service';

export function useSlides(presentationId: string) {
  const queryClient = useQueryClient();

  const slides = useQuery({
    queryKey: ['slides', presentationId],
    queryFn: () => SlideService.list(presentationId),
  });

  const reorder = useMutation({
    mutationFn: ({ from, to }: { from: number; to: number }) =>
      SlideService.reorder(presentationId, from, to),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['slides', presentationId] }),
  });

  return { slides, reorder };
}

// features/slides/containers/SlideEditorContainer.tsx — consumes the hook
import { useSlides } from '../hooks/useSlides';
import { SlideList } from '@/components/SlideList';
import { sortSlides } from '@/domain/presentation-logic'; // domain transforms data

export function SlideEditorContainer({ presentationId }: { presentationId: string }) {
  const { slides, reorder } = useSlides(presentationId);
  const sorted = slides.data ? sortSlides(slides.data) : [];

  return (
    <SlideList
      slides={sorted}
      isLoading={slides.isLoading}
      onReorder={(from, to) => reorder.mutate({ from, to })}
    />
  );
}
```

**Rules:**
- One custom hook per resource/domain entity — don't scatter `useQuery` calls across components
- The hook calls the **service class**, never the oRPC client or `fetch` directly
- What the hook hands back is already domain models — a `queryFn` returning a DTO puts the wire shape into the query cache, the container, and every component below it
- `queryKey` arrays must be consistent — define them as constants in `features/<name>/consts/` if reused
- Data transformation (sorting, filtering, deriving) happens in `domain/` functions, not inside the hook or component; *shape* translation happens in the adapter, not either of them
- Without oRPC, the service calls a plain HTTP client instead — every layer above it is unchanged
