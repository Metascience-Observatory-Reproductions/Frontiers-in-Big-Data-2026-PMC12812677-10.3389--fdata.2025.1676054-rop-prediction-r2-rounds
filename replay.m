% Regenerate the 56 R^2 values plotted in Figure 10 of Deng et al. 2026 (Front. Big Data 8:1676054).
% Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave's rng('default') is a different stream, so the MATLAB state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
first = rand(1, 2);            % check: 0.8147 0.9058 (counted among the 1309 earlier draws)
rand(1307, 1);                 % the rest of the 1309 earlier draws, discarded
r2 = 0.65 + 0.35*rand(56, 1);  % "Coefficient of determination R2", rounds 1-56 of Figure 10

P = dlmread('Frontiers-in-Big-Data-2026-PMC12812677-10.3389--fdata.2025.1676054-rop-prediction-r2-rounds.csv', ',', 1, 0);
pub = P(:, 4);                 % the R2 value of each plotted point, read off the figure in the PDF
tol = 5e-5;                    % 0.01 pt of the PDF page; the points are known to about 1e-5
fprintf('first draws: %.4f %.4f\n', first);
fprintf('largest |published - generated| = %.1e (tolerance %g)\n', max(abs(pub - r2)), tol);
fprintf('%d of %d plotted R2 values reproduced within %g in MATLAB/Octave.\n', nnz(abs(pub - r2) <= tol), numel(pub), tol);
