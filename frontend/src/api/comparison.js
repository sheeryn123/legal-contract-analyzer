import client from './client';

export const comparisonApi = {
  compare: (contractIdA, contractIdB) =>
    client.post('/comparison/', {
      contract_id_a: contractIdA,
      contract_id_b: contractIdB,
    }),
};
