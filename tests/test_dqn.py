import config
from model import dqn

import pytest
import torch
from omegaconf import OmegaConf

N_ACTIONS = 4

def _build_model(name: str, eps: float) -> dqn.DeepQNetwork:
    cfg = OmegaConf.structured(config.Config)
    cfg.algorithm.dqn.eps_start = eps
    cfg.algorithm.dqn.eps_end = eps
    if name == "mlp":
        return dqn.build_mlp_model(cfg, input_size=4, output_size=N_ACTIONS)
    if name == "mlp_op":
        return dqn.build_mlp_op_model(cfg, one_hot_length=10, output_size=N_ACTIONS)
    return dqn.build_set_transformer_model(cfg, dim_output=N_ACTIONS, num_states=7, num_rounds=3)

# rows 0 and 1 are the same inbox up to permutation
STATES = torch.tensor([[7, 5, 6, 6], [7, 6, 5, 6], [7, 6, 6, 6]])

@pytest.mark.parametrize("name", ["mlp", "mlp_op", "set_transformer"])
def test_get_action_explores(name):
    """ eps=1: every action is tried, not only the greedy one """
    torch.manual_seed(0)
    model = _build_model(name, eps=1.0)
    actions = torch.stack([model.get_action(STATES)[0] for _ in range(200)])
    for node in range(STATES.shape[0]):
        assert set(actions[:, node].tolist()) == set(range(N_ACTIONS))
    if name != "mlp": # the permutation constraint also holds for random actions
        assert torch.equal(actions[:, 0], actions[:, 1])

@pytest.mark.parametrize("name", ["mlp", "mlp_op", "set_transformer"])
def test_get_action_greedy_without_exploration(name):
    """ eps=0: always the greedy action """
    torch.manual_seed(0)
    model = _build_model(name, eps=0.0)
    greedy = model.get_greedy_action(STATES)
    for _ in range(20):
        assert torch.equal(model.get_action(STATES)[0], greedy)
