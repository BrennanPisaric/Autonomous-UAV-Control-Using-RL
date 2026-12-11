"""Save a PyTorch actor as an rl_tools checkpoint (.h5), the format the C++ evaluator reads.

Layout: actor/layers/<i>/{weights,biases}/parameters holds the network. rl_tools' loader also
expects optimizer state and layer buffers, so those are written as zeros.
Weights are (out, in) as in torch.nn.Linear; biases are (1, out).
"""
import h5py
import numpy as np

BATCH = 256  # batch size of the layer buffers rl_tools expects


def save_actor_h5(actor, path):
    """Write `actor` (anything with `.layers`, a list of nn.Linear) to `path`."""
    with h5py.File(path, 'w') as f:
        layers = f.create_group('actor').create_group('layers')
        for i, lin in enumerate(actor.layers):
            g = layers.create_group(str(i))
            for kind, tensor in (('weights', lin.weight), ('biases', lin.bias[None, :])):
                arr = tensor.detach().cpu().numpy().astype(np.float32)
                p = g.create_group(kind)
                p['parameters'] = arr
                # Optimizer state: unused by the evaluator, but the loader needs the datasets.
                for extra in ('gradient', 'gradient_first_order_moment', 'gradient_second_order_moment'):
                    p[extra] = np.zeros_like(arr)
            g['output'] = np.zeros((BATCH, lin.out_features), np.float32)
            g['pre_activations'] = np.zeros((BATCH, lin.out_features), np.float32)
