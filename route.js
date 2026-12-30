/* World-space paths on the same 20 cm samples as the walking controller.
 * The baked obstacle mask already includes the student's 26 cm radius. */
var campusRoute = (() => {
  'use strict';
  const WALL = 255, STEP = 13, CLOSED = 16;
  // Reuse the search buffers. A zero direction means the cost is uninitialised.
  let back = new Uint8Array(0), cost = new Uint16Array(0);
  let queue = new Int32Array(8192), scores = new Int32Array(8192), count;

  function push(cell, score) {
    if (count === queue.length) {
      const a = new Int32Array(count * 2), b = new Int32Array(count * 2);
      a.set(queue);
      b.set(scores);
      queue = a;
      scores = b;
    }
    let i = count++;
    while (i) {
      const p = (i - 1) >> 1;
      if (scores[p] <= score) break;
      scores[i] = scores[p];
      queue[i] = queue[p];
      i = p;
    }
    scores[i] = score;
    queue[i] = cell;
  }

  function pop() {
    const top = queue[0], score = scores[--count], cell = queue[count];
    let i = 0;
    while (2 * i + 1 < count) {
      let child = 2 * i + 1;
      if (child + 1 < count && scores[child + 1] < scores[child]) child++;
      if (scores[child] >= score) break;
      scores[i] = scores[child];
      queue[i] = queue[child];
      i = child;
    }
    scores[i] = score;
    queue[i] = cell;
    return top;
  }

  return function campusRoute(field, grid, x0, y0, x1, y1) {
    const {x: ox, y: oy, w, h, step} = grid;
    const size = w * h;
    if (field.length < size || !(step > 0)) return null;
    const start = [(x0 - ox) / step, (y0 - oy) / step];
    const end = [(x1 - ox) / step, (y1 - oy) / step];
    const sx = Math.round(start[0]), sy = Math.round(start[1]);
    const tx = Math.round(end[0]), ty = Math.round(end[1]);
    if (!(sx >= 0 && sy >= 0 && sx < w && sy < h &&
          tx >= 0 && ty >= 0 && tx < w && ty < h)) return null;
    const src = sx + sy * w, dst = tx + ty * w;
    if (field[src] === WALL || field[dst] === WALL) return null;

    function pass(a, b) {
      return field[b] !== WALL && Math.abs(field[a] - field[b]) <= STEP;
    }
    function corner(i, dx, dy) {
      const n = i + dx + dy;
      return pass(i, i + dx) && pass(i, i + dy) &&
             pass(i + dx, n) && pass(i + dy, n);
    }
    function clear(i) {
      return pass(i, i - 1) && pass(i, i + 1) &&
             pass(i, i - w) && pass(i, i + w);
    }

    // Traverse the grid boundaries crossed by the actual segment, including
    // fractional start/end points. Near a corner the controller can cross
    // either axis first in one 7.5 cm movement step, so test both orders.
    function visible(a, b, margin) {
      let x = Math.round(a[0]), y = Math.round(a[1]), i = x + y * w;
      const ex = Math.round(b[0]), ey = Math.round(b[1]);
      const dx = Math.sign(b[0] - a[0]), dy = Math.sign(b[1] - a[1]);
      const vx = Math.abs(b[0] - a[0]), vy = Math.abs(b[1] - a[1]);
      const hopX = vx ? 1 / vx : Infinity, hopY = vy ? 1 / vy : Infinity;
      let u = vx ? (.5 + dx * (x - a[0])) * hopX : Infinity;
      let v = vy ? (.5 + dy * (y - a[1])) * hopY : Infinity;
      const tolerance = .075 / (step * Math.hypot(vx, vy)) + 1e-9;
      while (x !== ex || y !== ey) {
        if (x !== ex && y !== ey && Math.abs(u - v) <= tolerance &&
            !corner(i, dx, dy * w)) return false;
        const prev = i;
        if (y === ey || (x !== ex && u < v)) {
          x += dx;
          i += dx;
          u += hopX;
        } else {
          y += dy;
          i += dy * w;
          v += hopY;
        }
        if (!pass(prev, i) || (margin && !clear(i))) return false;
      }
      return true;
    }

    if (src === dst || visible(start, end, true)) return [[x0, y0], [x1, y1]];
    if (back.length < size) {
      back = new Uint8Array(size);
      cost = new Uint16Array(size);
    } else back.fill(0, 0, size);
    const xs = [1, -1, 0, 0, 1, 1, -1, -1];
    const ys = [0, 0, 1, -1, 1, -1, 1, -1];
    const offsets = xs.map((x, k) => x + ys[k] * w);
    count = 0;
    cost[src] = 0;
    back[src] = 9;
    push(src, 0);
    // Weighted A*. Allow narrow doorways but prefer a spare cell beside walls.
    while (count) {
      const i = pop();
      if (i === dst) break;
      if (back[i] & CLOSED) continue;
      back[i] |= CLOSED;
      const x = i % w, y = (i - x) / w;
      for (let k = 0; k < 8; k++) {
        const xx = x + xs[k], yy = y + ys[k];
        if (xx < 0 || xx >= w || yy < 0 || yy >= h) continue;
        const n = i + offsets[k];
        if ((back[n] & CLOSED) || !pass(i, n)) continue;
        let g = cost[i] + (k < 4 ? 5 : 7);
        if (back[n] && cost[n] <= g) continue;
        if (k >= 4 && !corner(i, xs[k], ys[k] * w)) continue;
        if (!clear(n)) g += 4;
        if (back[n] && cost[n] <= g) continue;
        cost[n] = Math.min(65535, g);
        back[n] = k + 1;
        const a = Math.abs(tx - xx), b = Math.abs(ty - yy);
        push(n, g * 4 + 25 * Math.max(a, b) + 10 * Math.min(a, b));
      }
    }
    if (!back[dst]) return null;
    const path = [end];
    for (let i = dst; ; i -= offsets[(back[i] & 15) - 1]) {
      path.push([i % w, Math.floor(i / w)]);
      if (i === src) break;
    }
    path.push(start);
    path.reverse();

    // Extend each sightline exponentially, then refine its last visible cell.
    const points = [[x0, y0]], last = path.length - 1;
    for (let i = 0; i < last;) {
      const a = path[i];
      const margin = clear(Math.round(a[0]) + Math.round(a[1]) * w);
      let lo = i + 1, hi = last;
      if (visible(a, end, margin)) break;
      while (lo * 2 - i < hi) {
        const test = lo * 2 - i;
        if (!visible(a, path[test], margin)) {
          hi = test;
          break;
        }
        lo = test;
      }
      while (lo + 1 < hi) {
        const test = (lo + hi) >> 1;
        if (visible(a, path[test], margin)) lo = test;
        else hi = test;
      }
      i = lo;
      if (i === last) break;
      const p = path[i];
      if (p[0] !== a[0] || p[1] !== a[1])
        points.push([ox + p[0] * step, oy + p[1] * step]);
    }
    points.push([x1, y1]);
    return points;
  };
})();
